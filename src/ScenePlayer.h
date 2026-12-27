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

  void configure(AsyncWebServer *server);

  // For the clock task. They use the display buffer, so only call them holding memMutex.
  void loop();
  bool stop();              // Also gives the LEDs back. Returns false if nothing was playing
  bool available();         // Whether there are any scenes
  // Whether this visit to the scenes has shown enough, or there's nothing that can be shown
  bool visitDone(uint8_t plays);

  // For any task. What they ask for is done by loop().
  void visit() { visiting = true; }         // The display changed to scenes, or it's time for the next one
  void restart() { restarting = true; }     // Something else drew on the displays, or used their buffer
  bool playing() { return active; }

  // For the LEDs' task. Each zone's color if a scene has them, see SceneLights.h, otherwise false.
  bool getLights(uint8_t colors[SceneLights::ZONES][3]);

  // The weather needs the display buffer and most of the memory, so it waits for a gap between scenes
  void waitForGap();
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
  bool endPlay();
  void releaseLights();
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

  // Only used by the clock task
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
