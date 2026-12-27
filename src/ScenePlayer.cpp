// The rest of the firmware is built to be small, but playing GIFs has to be fast
#pragma GCC optimize("O2")

#include "ScenePlayer.h"
#include "IPSClock.h"
#include "TFTs.h"
#include <LittleFS.h>
#include <fcntl.h>
#include <unistd.h>
#include <new>

extern void fsChanged();
extern size_t fsFreeBytes();
extern void broadcastFSChange();

ScenePlayer scenePlayer;

static const char *const DIR = "/scenes";
static const char *const MOUNTED_DIR = "/littlefs/scenes";
static const char *const SCRIPT = "scene.txt";
static const size_t MAX_SCRIPT = 8192;
static const uint32_t HOLD = 20000;         // ms after the last file that's sent
static const uint32_t RETRY = 10000;        // ms after one couldn't be played
static const uint32_t GIVE_UP = 8000;       // ms until auto-switch moves on instead, so it has to be less
static const size_t SPARE = 100 * 1024;     // Leaves room for the clock's own files

static_assert(SceneEngine::WIDTH == TFT_WIDTH && SceneEngine::HEIGHT == TFT_HEIGHT && SceneEngine::TUBES == NUM_DIGITS, "Scenes are for these displays");

// From the left
static const uint8_t displays[NUM_DIGITS] = { HOURS_TENS, HOURS_ONES, MINUTES_TENS, MINUTES_ONES, SECONDS_TENS, SECONDS_ONES };

// Pixels waiting to be sent. TFT_eSPI can read up to 64 bytes past the end of what it's given.
static const int SEND_PIXELS = 512;
static uint16_t sendBuffer[SEND_PIXELS + 32] __attribute__((aligned(4)));

// Lower case letters, digits, - and _, so nothing outside the scenes' folder can be reached
static bool validName(const String &name, size_t most) {
  if (name.length() == 0 || name.length() > most) {
    return false;
  }
  for (size_t i = 0; i < name.length(); i++) {
    char c = name[i];
    if (!islower((unsigned char)c) && !isdigit((unsigned char)c) && c != '-' && c != '_') {
      return false;
    }
  }
  return true;
}

static bool validFile(const String &file) {
  return file == SCRIPT || (file.endsWith(".gif") && validName(file.substring(0, file.length() - 4), 40));
}

static String baseName(const String &path) {
  return path.substring(path.lastIndexOf('/') + 1);
}

// In alphabetical order. A folder without a script is one that hasn't finished arriving.
static std::vector<String> listScenes() {
  std::vector<String> scenes;
  fs::File dir = LittleFS.open(DIR);
  if (dir) {
    for (String path = dir.getNextFileName(); path.length() > 0; path = dir.getNextFileName()) {
      String scene = baseName(path);
      if (validName(scene, 24) && LittleFS.exists(String(DIR) + "/" + scene + "/" + SCRIPT)) {
        scenes.push_back(scene);
      }
    }
    dir.close();
  }
  std::sort(scenes.begin(), scenes.end(), [](const String &a, const String &b) { return a.compareTo(b) < 0; });
  return scenes;
}

/*
 * What the engine needs
 */

void *ScenePlayer::open(const char *file) {
  char path[112];
  snprintf(path, sizeof(path), "%s/%s/%s", MOUNTED_DIR, name, file);
  int fd = ::open(path, O_RDONLY);
  return fd < 0 ? NULL : (void*)(intptr_t)(fd + 1);   // So that 0 isn't NULL
}

int ScenePlayer::read(void *file, uint8_t *buffer, int size) {
  return ::read((intptr_t)file - 1, buffer, size);
}

bool ScenePlayer::seek(void *file, uint32_t position) {
  return lseek((intptr_t)file - 1, position, SEEK_SET) == (off_t)position;
}

void ScenePlayer::close(void *file) {
  ::close((intptr_t)file - 1);
}

void ScenePlayer::beginDraw(uint8_t tube, uint16_t x, uint16_t y, uint16_t w, uint16_t h) {
  tfts->claim();
  savedMap = tfts->chip_select.getDigitMap();
  savedSwap = tfts->getSwapBytes();
  tfts->setSwapBytes(false);    // The palette already is
  tfts->chip_select.setDigit(displays[tube]);
  tfts->startWrite();
  tfts->setAddrWindow(x, y, w, h);
  toSend = 0;
}

void ScenePlayer::drawRow(const uint8_t *pixels, uint16_t count, const uint16_t *palette) {
  while (count > 0) {
    int n = std::min((int)count, SEND_PIXELS - toSend);
    uint16_t *to = sendBuffer + toSend;
    for (int i = 0; i < n; i++) {
      to[i] = palette[pixels[i]];
    }
    pixels += n;
    count -= n;
    toSend += n;
    if (toSend == SEND_PIXELS) {
      flush();
    }
  }
}

void ScenePlayer::flush() {
  if (toSend > 0) {
    tfts->pushPixels(sendBuffer, toSend);
    toSend = 0;
  }
}

void ScenePlayer::endDraw() {
  flush();
  tfts->endWrite();
  tfts->setSwapBytes(savedSwap);
  tfts->chip_select.setDigitMap(savedMap, true);
  tfts->release();
}

// Fades carry on by themselves from here, so they're smooth however long drawing takes
void ScenePlayer::changeLights(const LightChange &change) {
  portENTER_CRITICAL(&lightsMux);
  if (!lightsOn) {
    lights.clear();
    lightsOn = true;
  }
  lights.apply(change, startedAt + change.at);
  portEXIT_CRITICAL(&lightsMux);
}

void ScenePlayer::releaseLights() {
  portENTER_CRITICAL(&lightsMux);
  lightsOn = false;
  portEXIT_CRITICAL(&lightsMux);
}

bool ScenePlayer::getLights(uint8_t colors[SceneLights::ZONES][3]) {
  portENTER_CRITICAL(&lightsMux);
  bool on = lightsOn;
  if (on) {
    uint32_t now = millis();
    for (int z = 0; z < SceneLights::ZONES; z++) {
      lights.get(z, now, colors[z]);
    }
  }
  portEXIT_CRITICAL(&lightsMux);
  return on;
}

/*
 * Playing
 */

bool ScenePlayer::held() {
  if (holding && millis() - heldAt > HOLD) {
    holding = false;
  }
  return holding;
}

bool ScenePlayer::stop() {
  releaseLights();
  return endPlay();
}

// Frees everything between plays, so the weather can have the memory. The LEDs stay as they are, like the
// displays, so they don't flash between plays.
bool ScenePlayer::endPlay() {
  if (!active) {
    return false;
  }
  if (engine != NULL) {
    engine->end();
    delete engine;
    engine = NULL;
  }
  free(script);
  script = NULL;
  active = false;     // Last, as the files can be deleted from now on
  return true;
}

void ScenePlayer::fail(const char *why) {
  stop();
  problem = why;
  advance = true;     // Another one might work
  failed = true;
  failedAt = millis();
  tfts->setStatus("Scene", why);
}

void ScenePlayer::begin() {
  active = true;      // Before looking whether it's held, see hold()
  if (held()) {
    active = false;
    return;
  }

  std::vector<String> scenes = listScenes();
  listStale = false;
  anyScenes = !scenes.empty();
  if (scenes.empty()) {
    return fail("none here");
  }

  if (getSceneOrder().value == TAKE_TURNS) {
    // After the one before, even if that has been deleted. Without one, the chosen scene is first.
    const String last = name[0] != 0 ? String(name) : getScene().value;
    bool found = std::find(scenes.begin(), scenes.end(), last) != scenes.end();
    if (!found || (advance && name[0] != 0)) {
      auto after = std::find_if(scenes.begin(), scenes.end(), [&](const String &scene) { return scene.compareTo(last) > 0; });
      strlcpy(name, (after != scenes.end() ? *after : scenes[0]).c_str(), sizeof(name));
    } else {
      strlcpy(name, last.c_str(), sizeof(name));
    }
  } else {
    bool found = std::find(scenes.begin(), scenes.end(), getScene().value) != scenes.end();
    strlcpy(name, (found ? getScene().value : scenes[0]).c_str(), sizeof(name));
  }
  advance = false;

  engine = new (std::nothrow) SceneEngine;
  script = (char*)malloc(MAX_SCRIPT + 1);
  if (engine == NULL || script == NULL) {
    delete engine;    // It has no files to close yet
    engine = NULL;
    return fail("no memory");
  }

  void *file = open(SCRIPT);
  int size = file != NULL ? read(file, (uint8_t*)script, MAX_SCRIPT + 1) : 0;
  if (file != NULL) {
    close(file);
  }
  const char *why = "script error";
  if (size > 0 && size <= (int)MAX_SCRIPT) {
    script[size] = 0;
    why = engine->load(script, this, StaticSprite::output_buffer);
  } else {
    delete engine;
    engine = NULL;
  }
  if (why != NULL) {
    return fail(why);
  }

  if (!engine->hasLights()) {
    releaseLights();    // In case the one before had them
  }

  failed = false;
  problem = "";
  stackLeft = uxTaskGetStackHighWaterMark(NULL);
  slowest = late = 0;
  startedAt = tickedAt = millis();
}

void ScenePlayer::loop() {
  if (held()) {
    stop();
    return;
  }
  if (visiting.exchange(false)) {
    endPlay();
    advance = true;
    visitPlays = 0;
    failed = false;
  }
  if (restarting.exchange(false)) {
    endPlay();
  }

  if (!active) {
    if (gapWanted || tfts->hasStatus() || (failed && millis() - failedAt < RETRY)) {
      return;
    }
    begin();
    if (!active) {
      return;
    }
  }

  // If something kept the clock busy, carry on from where the scene was rather than rushing to catch up
  uint32_t now = millis();
  if (now - tickedAt > 300) {
    startedAt += now - tickedAt - 20;
  }
  tickedAt = now;

  uint32_t t = now - startedAt;
  if (t >= engine->getLength()) {
    endPlay();
    plays++;
    if (visitPlays < 255) {
      visitPlays++;
    }
    if (!IPSClock::getAutoSwitch().value) {
      advance = true;     // With auto-switch, that's when scenes come round again
    }
    return;
  }

  const char *why = engine->tick(t);
  uint32_t took = millis() - now;
  if (took > slowest) {
    slowest = took;
  }
  if (took > 80) {
    late++;
  }
  if (why != NULL) {
    fail(why);
  }
}

bool ScenePlayer::available() {
  if (listStale && !held()) {
    listStale = false;
    anyScenes = !listScenes().empty();
  }
  return anyScenes;
}

bool ScenePlayer::visitDone(uint8_t plays) {
  if (visiting) {
    return false;     // It hasn't started
  }
  return visitPlays >= plays || (failed && millis() - failedAt > GIVE_UP);
}

void ScenePlayer::waitForGap() {
  gapWanted = true;
  for (int i = 0; active && i < 6200; i++) {    // Longer than the longest scene
    delay(100);
  }
}

/*
 * Sending scenes to the clock. Files can't be replaced or deleted while they're open, so the player stops first.
 */

// Returns false, having answered, if the player hasn't stopped yet. Asking again a moment later works.
bool ScenePlayer::hold(AsyncWebServerRequest *request) {
  heldAt = millis();
  holding = true;
  listStale = true;
  if (active) {
    if (request != NULL) {
      request->send(409, "text/plain", "Stopping the scene, try again");
    }
    return false;
  }
  return true;
}

void ScenePlayer::listHandler(AsyncWebServerRequest *request) {
  std::vector<String> scenes = listScenes();
  String names, sizes;
  bool withSizes = !request->hasArg("names");   // They take a while, and the web UI doesn't need them

  for (const String &scene : scenes) {
    if (names.length() > 0) {
      names += ',';
      sizes += ',';
    }
    names += "\"" + scene + "\"";
    size_t bytes = 0;
    if (withSizes) {
      fs::File dir = LittleFS.open(String(DIR) + "/" + scene);
      for (fs::File file = dir.openNextFile(); file; file = dir.openNextFile()) {
        bytes += (file.size() + 4095) / 4096 * 4096;
      }
    }
    sizes += String(bytes);
  }

  String json = "{\"scenes\":[" + names + "]";
  if (withSizes) {
    json += ",\"sizes\":[" + sizes + "],\"free\":" + String(fsFreeBytes());
  }
  json += ",\"scene\":" + getScene().toJSON() + ",\"playing\":" + (active ? "true" : "false") + ",\"plays\":" + String((uint32_t)plays)
    + ",\"slowest\":" + String((uint32_t)slowest) + ",\"late\":" + String((uint32_t)late) + ",\"stack\":" + String((uint32_t)stackLeft)
    + ",\"lights\":true"    // So send_scene.py can tell that scripts can have them
    + ",\"heap\":" + String(ESP.getMinFreeHeap()) + ",\"problem\":\"" + (const char*)problem + "\"}";
  request->send(200, "application/json", json);
}

// A few files at a time, as each takes a while. Ask again while it answers "more".
void ScenePlayer::deleteHandler(AsyncWebServerRequest *request) {
  String scene = request->arg("scene");
  if (!validName(scene, 24)) {
    request->send(400, "text/plain", "Bad name");
    return;
  }
  if (!hold(request)) {
    return;
  }

  String folder = String(DIR) + "/" + scene;
  if (!LittleFS.exists(folder)) {
    request->send(200, "text/plain", "done");
    return;
  }
  LittleFS.remove(folder + "/" + SCRIPT);   // First, so that what's left isn't taken for a scene

  for (int i = 0; i < 6; i++) {
    fs::File dir = LittleFS.open(folder);
    String path = dir.getNextFileName();
    dir.close();
    if (path.length() == 0) {
      bool removed = LittleFS.rmdir(folder);
      fsChanged();
      broadcastFSChange();
      request->send(removed ? 200 : 500, "text/plain", removed ? "done" : "Delete failed");
      return;
    }
    if (!LittleFS.remove(path)) {
      request->send(500, "text/plain", "Delete failed");
      return;
    }
  }
  fsChanged();
  request->send(200, "text/plain", "more");
}

struct SceneUpload { int code; const char *message; char path[80]; };

void ScenePlayer::uploadHandler(AsyncWebServerRequest *request, const String &filename, size_t index, uint8_t *data, size_t len, bool final) {
  if (index == 0 && request->_tempObject == NULL) {
    SceneUpload *upload = (SceneUpload*)malloc(sizeof(SceneUpload));    // The request frees it
    if (upload == NULL) {
      return;
    }
    upload->code = 200;
    upload->message = "File uploaded";
    request->_tempObject = upload;
    fsChanged();

    String scene = request->arg("scene");
    if (!validName(scene, 24) || !validFile(filename)) {
      upload->code = 415;
      upload->message = "Bad name";
    } else if (!hold(NULL)) {
      upload->code = 409;
      upload->message = "Stopping the scene, try again";
    } else if (request->contentLength() + SPARE > fsFreeBytes()) {
      upload->code = 507;
      upload->message = "Not enough space";
    } else {
      LittleFS.mkdir(DIR);
      LittleFS.mkdir(String(DIR) + "/" + scene);
      snprintf(upload->path, sizeof(upload->path), "%s/%s/%s", DIR, scene.c_str(), filename.c_str());
      request->_tempFile = LittleFS.open(upload->path, "w");
      if (!request->_tempFile) {
        upload->code = 500;
        upload->message = "Could not create file";
      }
    }
  }

  SceneUpload *upload = (SceneUpload*)request->_tempObject;
  if (upload == NULL || !request->_tempFile) {
    return;   // Failed already
  }

  heldAt = millis();
  holding = true;
  if (len > 0 && request->_tempFile.write(data, len) != len) {
    upload->code = 500;
    upload->message = "Write failed";
    request->_tempFile.close();
    LittleFS.remove(upload->path);
  } else if (final) {
    request->_tempFile.close();
  }
  fsChanged();
  listStale = true;
}

void ScenePlayer::configure(AsyncWebServer *server) {
  server->on("/scene_list", HTTP_GET, [this](AsyncWebServerRequest *request) { listHandler(request); });
  server->on("/scene_delete", HTTP_POST, [this](AsyncWebServerRequest *request) { deleteHandler(request); });
  server->on("/scene_file", HTTP_POST, [](AsyncWebServerRequest *request) {
    SceneUpload *upload = (SceneUpload*)request->_tempObject;
    request->send(upload != NULL ? upload->code : 400, "text/plain", upload != NULL ? upload->message : "No file");
  }, [this](AsyncWebServerRequest *request, String filename, size_t index, uint8_t *data, size_t len, bool final) {
    uploadHandler(request, filename, index, data, len, final);
  });
  // Once everything has been sent, rather than waiting for the hold to run out
  server->on("/scene_release", HTTP_POST, [this](AsyncWebServerRequest *request) {
    listStale = true;
    failed = false;
    holding = false;
    broadcastFSChange();
    request->send(200, "text/plain", "done");
  });
}
