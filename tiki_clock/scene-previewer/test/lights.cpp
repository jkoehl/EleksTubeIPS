// Reads scripts from stdin, each ending with a line that's just =, and writes the lights' colors every 40 ms in hex,
// or "bad" if the clock would refuse the script. With "map", writes which zones light each of 34 LEDs instead.
#include "SceneEngine.h"
#include <stdio.h>
#include <iostream>
#include <memory>
#include <string>
#include <vector>

struct Lights : SceneIO {
  SceneLights lights;
  virtual ~Lights() {}
  void *open(const char *) override { return NULL; }    // Pictures don't matter here
  int read(void *, uint8_t *, int) override { return 0; }
  bool seek(void *, uint32_t) override { return false; }
  void close(void *) override {}
  void beginDraw(uint8_t, uint16_t, uint16_t, uint16_t, uint16_t) override {}
  void drawRow(const uint8_t *, uint16_t, const uint16_t *) override {}
  void endDraw() override {}
  void changeLights(const LightChange &change) override { lights.apply(change, change.at); }
};

int main(int argc, char **) {
  if (argc > 1) {
    for (int led = 0; led < 34; led++) {
      uint8_t zone, part;
      SceneLights::locate(led, 34, zone, part);
      printf("%d %d %d\n", led, zone, part);
    }
    return 0;
  }
  std::string script, line;
  std::vector<uint8_t> canvas(SceneEngine::CANVAS_BYTES);
  while (std::getline(std::cin, line)) {
    if (line != "=") {
      script += line + "\n";
      continue;
    }
    auto io = std::make_unique<Lights>();
    auto engine = std::make_unique<SceneEngine>();
    if (engine->load(&script[0], io.get(), canvas.data()) != NULL) {
      puts("bad");
    } else {
      for (uint32_t ms = 0; ms < engine->getLength(); ms += 10) {
        engine->tick(ms);
        uint8_t c[3];
        for (int z = 0; ms % 40 == 0 && z < SceneLights::ZONES; z++) {
          io->lights.get(z, ms, c);
          printf("%02x%02x%02x", c[0], c[1], c[2]);
        }
      }
      puts("");
    }
    engine->end();
    script.clear();
  }
}
