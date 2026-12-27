// Plays a packed scene with the clock's own code, calling it every 10 ms, and writes what all six displays show in
// the middle of every 80 ms, then the lights' colors. Usage: play_scene FOLDER OUTPUT
#include "SceneEngine.h"
#include <stdio.h>
#include <memory>
#include <string>
#include <vector>

struct Displays : SceneIO {
  std::string folder;
  uint16_t pixels[6][240 * 135] = {};
  int tube = 0, left = 0, row = 0, opened = 0;
  virtual ~Displays() {}

  void *open(const char *file) override {
    FILE *f = fopen((folder + "/" + file).c_str(), "rb");
    if (f) opened++;
    return f;
  }
  int read(void *f, uint8_t *buffer, int size) override { return fread(buffer, 1, size, (FILE*)f); }
  bool seek(void *f, uint32_t position) override { return fseek((FILE*)f, position, SEEK_SET) == 0; }
  void close(void *f) override { fclose((FILE*)f); opened--; }
  void beginDraw(uint8_t t, uint16_t x, uint16_t y, uint16_t, uint16_t) override { tube = t; left = x; row = y; }
  void drawRow(const uint8_t *from, uint16_t count, const uint16_t *palette) override {
    if (row >= 240 || left + count > 135) abort();
    for (int i = 0; i < count; i++) pixels[tube][row * 135 + left + i] = palette[from[i]];
    row++;
  }
  void endDraw() override {}
  SceneLights lights;
  void changeLights(const LightChange &change) override { lights.apply(change, change.at); }
};

int main(int argc, char **argv) {
  if (argc != 3) return 1;
  auto displays = std::make_unique<Displays>();
  displays->folder = argv[1];
  std::string script;
  FILE *f = fopen((displays->folder + "/scene.txt").c_str(), "rb"), *out = fopen(argv[2], "wb");
  if (!f || !out) return 1;
  for (int c; (c = fgetc(f)) != EOF;) script += (char)c;
  fclose(f);

  std::vector<uint8_t> canvas(SceneEngine::CANVAS_BYTES);
  auto engine = std::make_unique<SceneEngine>();
  const char *problem = engine->load(&script[0], displays.get(), canvas.data());
  // How it starts can be shown before it does, a tube at a time, and has to look the same
  for (int tube = 5; !problem && tube >= 0; tube--) problem = engine->drawOpening(tube);
  std::vector<uint8_t> opening((uint8_t*)displays->pixels, (uint8_t*)displays->pixels + sizeof(displays->pixels));
  memset(displays->pixels, 0, sizeof(displays->pixels));
  for (uint32_t ms = 0; !problem && ms < engine->getLength(); ms += 10) {
    problem = engine->tick(ms);
    if (ms == 0 && !problem && memcmp(opening.data(), displays->pixels, opening.size()) != 0) problem = "the opening is different";
    if (ms % 80 != 40) continue;
    fwrite(displays->pixels, 1, sizeof(displays->pixels), out);
    uint8_t colors[SceneLights::ZONES][3];
    for (int z = 0; z < SceneLights::ZONES; z++) displays->lights.get(z, ms, colors[z]);
    fwrite(colors, 1, sizeof(colors), out);
  }
  engine->end();
  fclose(out);
  if (problem) printf("Stopped: %s\n", problem);
  if (displays->opened) printf("%d files left open\n", displays->opened);
  return problem || displays->opened ? 1 : 0;
}
