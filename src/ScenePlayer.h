#ifndef SCENE_PLAYER_H
#define SCENE_PLAYER_H

#include <Arduino.h>
#include <ESPAsyncWebServer.h>
#include <ConfigItem.h>
#include <atomic>
#include <vector>
#include "SceneEngine.h"

// Plays the scenes in /scenes, each a folder with a scene.txt and its GIFs, across all the displays
class ScenePlayer : private SceneIO {
public:
  enum Order {
    ONE_SCENE = 0,    // The chosen one, over and over
    TAKE_TURNS        // Each scene in turn, or with auto-switch, the next one each time scenes come round
  };

  static StringConfigItem& getScene() { static StringConfigItem scene("scene", 25, ""); return scene; }   // Empty for the first there is
  static ByteConfigItem& getSceneOrder() { static ByteConfigItem scene_order("scene_order", ONE_SCENE); return scene_order; }

  // Shows at set times. The scenes are empty to take turns.
  static ByteConfigItem& getSceneEvery() { static ByteConfigItem scene_every("scene_every", 0); return scene_every; }    // Minutes, see SceneTimes, or 0 for none
  static StringConfigItem& getSceneHour() { static StringConfigItem scene_hour("scene_hour", 25, ""); return scene_hour; }    // On the hour
  static StringConfigItem& getSceneBetween() { static StringConfigItem scene_between("scene_between", 25, ""); return scene_between; }    // At the other times
  static IntConfigItem& getSceneWarning() { static IntConfigItem scene_warning("scene_warning", 60); return scene_warning; }    // Seconds of lights before a show
  static ByteConfigItem& getSceneReplays() { static ByteConfigItem scene_replays("scene_replays", 1); return scene_replays; }    // After the first time

  void configure(AsyncWebServer *server);

  // For the clock task. They use the display buffer, so only call them holding memMutex.
  void loop();
  bool stop();              // Also gives the LEDs back. Returns false if nothing was playing
  bool available();         // Whether there are any scenes
  // Whether this visit to the scenes has shown enough, or there's nothing that can be shown
  bool visitDone(uint8_t plays);

  // Shows at set times, see updateSceneTimes(). Index 0 is the show on the hour, and 1 those in between.
  bool showsReady();        // Looks up the scenes if need be. False if there are none, or they're being sent.
  const uint32_t *getClimaxes() { return climaxes; }
  // The lights pulse, and one tube after another changes to how the scene starts, the last of them just before it
  // It's given the ms until the show and of the whole warning. With keepLast, the rightmost tube doesn't
  // change, as it has the countdown.
  void warn(int which, uint32_t left, uint32_t all, bool keepLast);
  void redrawWarning() { opened = 0; }    // Something else drew over it
  bool endWarning();        // True if the displays need drawing again
  void startShow(int which);    // Then change the display to scenes, or call visit() if it's that already
  void endShow();
  void expectShow(bool soon) { showSoon = soon; }   // Keeps the weather from holding it up

  // For any task. What they ask for is done by loop().
  void visit() { visiting = true; }         // The display changed to scenes, or it's time for the next one
  void restart() { restarting = true; }     // Something else drew on the displays, or used their buffer
  bool playing() { return active; }

  // For the LEDs' task. Each zone's color if a scene has them, see SceneLights.h, otherwise false.
  bool getLights(uint8_t colors[SceneLights::ZONES][3]);

  // The weather needs the display buffer and most of the memory, so it waits for a gap between scenes
  void waitForGap();
  void showsChanged() { showsStale = true; }    // A setting for them
  void gapOver() { gapWanted = false; }

private:
  void *open(const char *file) override;
  int read(void *file, uint8_t *buffer, int size) override;
  bool seek(void *file, uint32_t position) override;
  void close(void *file) override;
  void beginDraw(uint8_t tube, uint16_t x, uint16_t y, uint16_t w, uint16_t h) override;
  void drawRow(const uint8_t *pixels, uint16_t count, const uint16_t *palette) override;
  void endDraw() override;
  void changeLights(const LightChange &change) override;

  void begin();
  bool borrow();
  bool endPlay();
  void releaseLights();
  const char *load(const char *scene);
  void unload();
  void fail(const char *why);
  void flush();
  bool held();
  bool hold(AsyncWebServerRequest *request);
  void listHandler(AsyncWebServerRequest *request);
  void deleteHandler(AsyncWebServerRequest *request);
  void uploadHandler(AsyncWebServerRequest *request, const String &filename, size_t index, uint8_t *data, size_t len, bool final);

  std::atomic<bool> active{false};
  std::atomic<bool> visiting{true}, restarting{false}, gapWanted{false}, listStale{true};
  std::atomic<bool> holding{false};         // While scenes are being sent or deleted
  std::atomic<uint32_t> heldAt{0};
  std::atomic<bool> failed{false};          // The latest try to play one
  std::atomic<uint32_t> slowest{0}, late{0}, plays{0};    // How well the latest play is going, in ms and calls
  std::atomic<uint32_t> stackLeft{0};
  std::atomic<const char*> problem{""};

  // Shared with the LEDs' task, so only used holding lightsMux
  portMUX_TYPE lightsMux = portMUX_INITIALIZER_UNLOCKED;
  SceneLights lights;
  bool lightsOn = false;

  std::atomic<bool> showsStale{true}, showSoon{false};

  // Only used by the clock task
  char shows[2][32] = {"", ""};             // The next scene for each kind of show
  uint32_t climaxes[2] = {0, 0};
  uint32_t warnings[2] = {0, 0};            // Colors
  uint8_t warned = 0;                       // 1 for a warning, 2 once it's nearly time
  uint8_t covered = 0;                      // A bit for each display that's done, as in TFTs
  uint8_t opened = 0;                       // A bit for each tube that has changed
  char show[32] = "";                       // What to play instead of the chosen scene during a show
  char lastShow[32] = "";
  SceneEngine *engine = NULL;
  char *script = NULL;
  char name[32] = "";                       // The scene that's playing, or played last
  bool advance = false;                     // Move on to the next one if they take turns
  uint8_t visitPlays = 0;
  bool anyScenes = false;
  uint32_t startedAt = 0, tickedAt = 0, failedAt = 0;

  uint8_t savedMap = 0;
  bool savedSwap = false;
  int toSend = 0;
};

extern ScenePlayer scenePlayer;

#endif // SCENE_PLAYER_H
