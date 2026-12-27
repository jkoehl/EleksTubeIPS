#ifndef SCENE_ENGINE_H
#define SCENE_ENGINE_H

#include <stdlib.h>
#include <algorithm>
#include "GifDecoder.h"
#include "SceneLights.h"

// Plays a scene: a script that says when each display shows a still or plays a GIF. Like GifDecoder.h, nothing
// in here needs the clock, so whole scenes can be tested on a computer.
//
// A script has a line for its length in seconds, and one for each thing that happens, in any order:
//   length 21
//   0    tube 1  play a.gif loop     until something else happens on that tube
//   0    tube 2  show b.gif          a still, which is a GIF with one frame
//   8.2  tube 3  play c.gif once
//   9    tube 1  finish              stop at the end of the loop
//   9.5  tube 3  freeze              stop right away
//   0    lights all  ffc870 70%      every LED, as a color in hex and a brightness
//   5    lights 5-6  ff2000 100% fade 1.5 flicker    behind and below tubes 5 and 6. Or pulse
//   climax 17.3                     its big moment, which is what's on the hour if it's shown at set times
//   warning ff2000                  the color of the lights before that, instead of amber
// Lights can also be tubes, for all those behind the tubes, or under, for all those underneath.
// Tube 1 is the leftmost. What a GIF showed last stays there. Two GIFs can play at once. Stills that change
// at the same time go one after another, so they don't hold up the GIFs.

// What the engine needs from whatever it runs on
class SceneIO {
public:
  virtual void *open(const char *file) = 0;   // NULL if it's missing
  virtual int read(void *file, uint8_t *buffer, int size) = 0;
  virtual bool seek(void *file, uint32_t position) = 0;
  virtual void close(void *file) = 0;
  // The part of a display that the rows after it are for, from the top. Tubes are 0 to 5.
  virtual void beginDraw(uint8_t tube, uint16_t x, uint16_t y, uint16_t w, uint16_t h) = 0;
  virtual void drawRow(const uint8_t *pixels, uint16_t count, const uint16_t *palette) = 0;
  virtual void endDraw() = 0;
  virtual void changeLights(const LightChange &change) = 0;
};

class SceneEngine {
public:
  static const uint8_t TUBES = 6;
  static const uint16_t WIDTH = 135, HEIGHT = 240;
  static const uint32_t CANVAS_BYTES = WIDTH * HEIGHT * 2;    // For both GIFs
  static const uint32_t STILL_GAP = 80;                       // ms
  static const uint8_t MAX_EVENTS = 96;
  static const uint8_t MAX_LIGHTS = 64;

  // Reads the script, which is changed and has to stay until this is done with, and so does the canvas.
  // Returns NULL if it can be played, otherwise what's wrong.
  const char *load(char *script, SceneIO *sceneIO, uint8_t *canvas) {
    io = sceneIO;
    count = next = 0;
    lightCount = nextLight = 0;
    length = climax = 0;
    warning = 0xffa000;
    for (int i = 0; i < 2; i++) {
      players[i].tube = NONE;
      players[i].canvas = canvas + i * WIDTH * HEIGHT;
    }

    char *rest = script;
    while (rest != NULL) {
      char *line = rest;
      rest = strpbrk(line, "\r\n");
      if (rest != NULL) *rest++ = 0;
      char *comment = strchr(line, '#');
      if (comment != NULL) *comment = 0;
      if (!parse(line)) return "script error";
    }
    if (length == 0) return "no length";
    if (climax > length) return "script error";

    std::stable_sort(events, events + count, [](const Event &a, const Event &b) { return a.at < b.at; });
    uint32_t still = 0;
    uint8_t started = 0;
    for (int i = 0; i < count; i++) {
      Event &event = events[i];
      if (event.at == 0 && (event.action == SHOW || event.action == PLAY)) started |= 1 << event.tube;
      if (event.action == SHOW && event.at > 0) {
        event.at = std::max(event.at, still);
        still = event.at + STILL_GAP;
      }
    }
    std::stable_sort(events, events + count, [](const Event &a, const Event &b) { return a.at < b.at; });
    if (started != (1 << TUBES) - 1) return "tube not set";

    std::stable_sort(lights, lights + lightCount, [](const LightChange &a, const LightChange &b) { return a.at < b.at; });
    uint16_t lit = 0;
    for (int i = 0; i < lightCount && lights[i].at == 0; i++) lit |= lights[i].zones;
    return lightCount == 0 || lit == SceneLights::ALL_ZONES ? NULL : "lights not set";
  }

  bool hasLights() { return lightCount > 0; }

  uint32_t getLength() { return length; }
  uint32_t getClimax() { return climax; }   // ms from the start
  uint32_t getWarning() { return warning; } // 0xrrggbb

  // Does whatever is due at t, in ms from the start of the scene. Call it often. Returns NULL, or what went wrong.
  const char *tick(uint32_t t) {
    // First, as drawing takes a while
    while (nextLight < lightCount && lights[nextLight].at <= t) io->changeLights(lights[nextLight++]);

    while (next < count && events[next].at <= t) {
      if (!start(events[next])) break;    // Until a GIF that's just ending has made way
      next++;
      if (error != NULL) return error;
    }

    for (Player &player : players) {
      if (player.tube != NONE && t >= player.due) step(player);
    }
    return error;
  }

  // Shows what's on a tube when the scene starts, without playing it. For before the first tick().
  const char *drawOpening(uint8_t tube) {
    for (int i = 0; i < count && events[i].at == 0; i++) {
      if (events[i].tube != tube || events[i].file == NULL) continue;
      Event event = events[i];
      event.action = SHOW;    // Of a GIF, that's its first frame
      start(event);
    }
    return error;
  }

  // Closes any files. Call it once it's been loaded, however it ends.
  void end() {
    for (Player &player : players) stop(player);
  }

private:
  static const uint8_t NONE = 255;
  enum Action : uint8_t { SHOW, PLAY, FREEZE, FINISH };
  struct Event { uint32_t at; const char *file; uint8_t tube; Action action; bool loop; };
  struct Player {
    SceneIO *io;
    void *file;
    uint8_t *canvas;    // What's on the display, as numbers in the GIF's palette. NULL to send rows as they come
    uint32_t due;
    uint8_t tube;
    bool loop;
    GifStream gif;
  };

  SceneIO *io;
  const char *error = NULL;
  uint32_t length, climax, warning;
  int count, next;
  Event events[MAX_EVENTS];
  int lightCount, nextLight;
  LightChange lights[MAX_LIGHTS];
  Player players[2];
  Player still;
  GifTables tables;

  static int readFile(void *context, uint8_t *buffer, int size) { Player *p = (Player*)context; return p->io->read(p->file, buffer, size); }
  static bool seekFile(void *context, uint32_t position) { Player *p = (Player*)context; return p->io->seek(p->file, position); }

  static bool seconds(const char *text, uint32_t &ms) {
    char *end;
    float value = strtof(text, &end);
    if (end == text || *end != 0 || !(value >= 0 && value <= 600)) return false;
    ms = (uint32_t)(value * 1000 + 0.5f);
    return true;
  }

  // Letters, digits, - and _, then .gif, so nothing outside the scene's folder can be opened
  static bool validFile(const char *file) {
    size_t size = strlen(file);
    if (size < 5 || size > 44 || strcmp(file + size - 4, ".gif") != 0) return false;
    for (size_t i = 0; i < size - 4; i++) {
      char c = file[i];
      if (!((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '_')) return false;
    }
    return true;
  }

  static bool hexColor(const char *text, uint32_t &color) {
    if (strlen(text) != 6 || strspn(text, "0123456789abcdef") != 6) return false;
    color = strtoul(text, NULL, 16);
    return true;
  }

  // The zones for all, tubes, under, 3 or 3-5. 0 if it's none of them.
  static uint16_t lightZones(const char *where) {
    if (strcmp(where, "all") == 0) return SceneLights::ALL_ZONES;
    if (strcmp(where, "tubes") == 0) return 0x3f;
    if (strcmp(where, "under") == 0) return 0x3f << TUBES;
    size_t size = strlen(where);
    if (size != 1 && (size != 3 || where[1] != '-')) return 0;
    char from = where[0], to = where[size - 1];
    if (from < '1' || to > '0' + TUBES || from > to) return 0;
    uint16_t zones = 0;
    for (char tube = from; tube <= to; tube++) zones |= (1 | 1 << TUBES) << (tube - '1');
    return zones;
  }

  // TIME lights WHERE COLOR PERCENT% [fade SECONDS] [flicker|pulse]
  bool parseLights(char **words, int n) {
    if (n < 5 || lightCount == MAX_LIGHTS) return false;
    LightChange &change = lights[lightCount++];
    change.zones = lightZones(words[2]);
    change.fade = 0;
    change.effect = LightChange::STEADY;
    if (!seconds(words[0], change.at) || change.zones == 0) return false;

    uint32_t color;
    if (!hexColor(words[3], color)) return false;
    for (int c = 0; c < 3; c++) change.rgb[c] = color >> (16 - 8 * c);

    size_t digits = strspn(words[4], "0123456789");
    if (digits < 1 || digits > 3 || strcmp(words[4] + digits, "%") != 0 || atoi(words[4]) > 100) return false;
    change.percent = atoi(words[4]);

    int i = 5;
    if (i < n && strcmp(words[i], "fade") == 0) {
      uint32_t fade;
      if (i + 1 >= n || !seconds(words[i + 1], fade) || fade > SceneLights::MAX_FADE) return false;
      change.fade = fade;
      i += 2;
    }
    if (i < n) {
      if (strcmp(words[i], "flicker") == 0) change.effect = LightChange::FLICKER;
      else if (strcmp(words[i], "pulse") == 0) change.effect = LightChange::PULSE;
      else return false;
      i++;
    }
    return i == n;
  }

  bool parse(char *line) {
    char *words[8], *save = NULL;
    int n = 0;
    for (char *word = strtok_r(line, " \t", &save); word != NULL; word = strtok_r(NULL, " \t", &save)) {
      if (n == 8) return strcmp(words[0], "name") == 0;
      words[n++] = word;
    }
    if (n == 0 || strcmp(words[0], "name") == 0) return true;
    if (strcmp(words[0], "length") == 0) return n == 2 && seconds(words[1], length);
    if (strcmp(words[0], "climax") == 0) return n == 2 && seconds(words[1], climax);
    if (strcmp(words[0], "warning") == 0) return n == 2 && hexColor(words[1], warning);

    if (n > 1 && strcmp(words[1], "lights") == 0) return parseLights(words, n);

    if (n < 4 || count == MAX_EVENTS || strcmp(words[1], "tube") != 0) return false;
    Event &event = events[count++];
    event.file = NULL;
    event.loop = false;
    if (!seconds(words[0], event.at) || words[2][0] < '1' || words[2][0] > '0' + TUBES || words[2][1] != 0) return false;
    event.tube = words[2][0] - '1';
    if (strcmp(words[3], "show") == 0) {
      event.action = SHOW;
      if (n != 5) return false;
    } else if (strcmp(words[3], "play") == 0) {
      event.action = PLAY;
      if (n != 6) return false;
      event.loop = strcmp(words[5], "loop") == 0;
      if (!event.loop && strcmp(words[5], "once") != 0) return false;
    } else {
      event.action = FINISH;
      if (strcmp(words[3], "freeze") == 0) event.action = FREEZE;
      else if (strcmp(words[3], "finish") != 0) return false;
      return n == 4;
    }
    event.file = words[4];
    return validFile(event.file);
  }

  void stop(Player &player) {
    if (player.tube != NONE) {
      io->close(player.file);
      player.tube = NONE;
    }
  }

  bool openFile(Player &player, const char *file) {
    player.io = io;
    player.file = io->open(file);
    if (player.file == NULL) {
      error = "file missing";
      return false;
    }
    if (!player.gif.open(readFile, seekFile, &player) || player.gif.width != WIDTH || player.gif.height != HEIGHT) {
      io->close(player.file);
      error = "bad GIF";
      return false;
    }
    return true;
  }

  // Returns false if it has to wait for a GIF to end
  bool start(const Event &event) {
    Player *current = NULL, *free = NULL;
    for (Player &player : players) {
      if (player.tube == event.tube) current = &player;
      else if (player.tube == NONE) free = &player;
    }

    if (event.action == FINISH) {
      if (current != NULL) current->loop = false;
      return true;
    }
    if (event.action == PLAY && current == NULL && free == NULL) return false;
    if (current != NULL) stop(*current);

    if (event.action == SHOW) {
      GifFrame frame;
      if (openFile(still, event.file)) {
        still.canvas = NULL;
        still.tube = event.tube;
        io->beginDraw(event.tube, 0, 0, WIDTH, HEIGHT);
        GifStream::Result result = still.gif.next(tables, frame, onRow, &still);
        io->endDraw();
        if (result != GifStream::FRAME || frame.w != WIDTH || frame.h != HEIGHT) error = "bad still";
        stop(still);
      }
    } else if (event.action == PLAY) {
      Player &player = current != NULL ? *current : *free;
      if (openFile(player, event.file)) {
        player.tube = event.tube;
        player.loop = event.loop;
        player.due = event.at;
      }
    }
    return true;
  }

  void step(Player &player) {
    GifFrame frame;
    GifStream::Result result = player.gif.next(tables, frame, onRow, &player);
    if (result == GifStream::END) {
      if (!player.loop) {
        stop(player);
        return;
      }
      result = player.gif.rewind() ? player.gif.next(tables, frame, onRow, &player) : GifStream::BAD;
    }
    if (result != GifStream::FRAME) {
      error = "bad GIF";
      return;
    }

    io->beginDraw(player.tube, frame.x, frame.y, frame.w, frame.h);
    for (int y = frame.y; y < frame.y + frame.h; y++) {
      io->drawRow(player.canvas + y * WIDTH + frame.x, frame.w, player.gif.palette);
    }
    io->endDraw();
    player.due += std::max((int)frame.delayMs, 20);
  }

  static void onRow(void *context, const GifFrame &frame, uint16_t row, const uint8_t *pixels) {
    Player *player = (Player*)context;
    if (player->canvas == NULL) {
      if (frame.w == WIDTH && frame.h == HEIGHT) player->io->drawRow(pixels, frame.w, player->gif.palette);
      return;
    }

    uint8_t *to = player->canvas + (frame.y + row) * WIDTH + frame.x;
    if (frame.transparent < 0) {
      memcpy(to, pixels, frame.w);
    } else {
      for (int i = 0; i < frame.w; i++) {
        if (pixels[i] != frame.transparent) to[i] = pixels[i];
      }
    }
  }
};

#endif // SCENE_ENGINE_H
