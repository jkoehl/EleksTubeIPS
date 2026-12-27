// Makes up clock faces and checks that the LEDs' colors match the digits rather than what's behind them
#include "PictureColor.h"
#include <functional>
#include <stdio.h>
#include <vector>

struct Color { int r, g, b; };
static const int W = 135, H = 240;

static Color ofHue(int degrees, int most = 255) {
  int x = degrees % 60 * most / 60, down = most - x;
  switch (degrees / 60 % 6) {
    case 0: return { most, x, 0 };
    case 1: return { down, most, 0 };
    case 2: return { 0, most, x };
    case 3: return { 0, down, most };
    case 4: return { x, 0, most };
    default: return { most, 0, down };
  }
}

// The strokes of a seven segment digit
static bool inDigit(int digit, int x, int y) {
  static const uint8_t segments[] = { 0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f };
  static const int boxes[][4] = { {30,40,105,55}, {90,40,105,125}, {90,115,105,200}, {30,185,105,200}, {30,115,45,200}, {30,40,45,125}, {30,112,105,127} };
  for (int s = 0; s < 7; s++)
    if (segments[digit] >> s & 1 && x >= boxes[s][0] && x < boxes[s][2] && y >= boxes[s][1] && y < boxes[s][3]) return true;
  return false;
}

static int wrong = 0, checks = 0;

static void check(const char *what, std::function<Color(int, int)> behind, std::function<Color(int)> digits, std::function<Color(int)> expected) {
  std::vector<PictureColor::Summary> set(10);
  std::vector<uint16_t> pixels(W * H);
  for (int n = 0; n < 10; n++) {
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
      Color c = inDigit(n, x, y) ? digits(n) : behind(x, y);
      uint16_t pixel = c.r >> 3 << 11 | c.g >> 2 << 5 | c.b >> 3;
      pixels[y * W + x] = pixel >> 8 | pixel << 8;
    }
    PictureColor::summarize(pixels.data(), W, H, set[n]);
  }
  PictureColor::Summary common;
  PictureColor::findCommon(set.data(), 10, common);
  for (int n = 0; n < 10; n++) {
    uint8_t rgb[3] = { 0, 0, 0 };
    bool lit = PictureColor::pick(set[n], common, rgb);
    Color want = expected(n);
    int off = abs(rgb[0] - want.r) + abs(rgb[1] - want.g) + abs(rgb[2] - want.b);
    checks++;
    if (lit != (want.r + want.g + want.b > 0) || off > 80) {
      wrong++;
      printf("  %s: %d is %02x%02x%02x, not %02x%02x%02x\n", what, n, rgb[0], rgb[1], rgb[2], want.r, want.g, want.b);
    }
  }
}

int main() {
  auto flat = [](Color c) { return [c](int, int) { return c; }; };
  auto same = [](Color c) { return [c](int) { return c; }; };
  auto hues = [](int n) { return ofHue(n * 36); };
  const Color black = {0, 0, 0}, white = {255, 255, 255}, warm = {255, 190, 120};

  check("colors on black", flat(black), hues, hues);
  check("colors on white", flat(white), hues, hues);
  check("dark colors", flat(black), [](int n) { return ofHue(n * 36, 90); }, hues);
  // Whatever color is behind them. A digit in the same one can't be told apart, but has that color anyway.
  for (int hue = 0; hue < 360; hue += 36) check("colors on a color", flat(ofHue(hue)), hues, hues);
  check("colors on a rainbow", [](int, int y) { return ofHue(y * 3 / 2, 150); }, hues, hues);
  check("colors on a colorful shelf", [&](int, int y) { return y > 190 ? Color{255, 128, 0} : black; }, hues, hues);
  // All one color
  for (int hue = 0; hue < 360; hue += 20) check("one color", flat(black), same(ofHue(hue)), same(ofHue(hue)));
  check("white on blue", flat({0, 0, 255}), same(white), same({0, 0, 255}));
  check("black on yellow", flat({255, 255, 0}), same(black), same({255, 255, 0}));
  // No color, or nothing
  check("white on black", flat(black), same(white), same(warm));
  check("black on white", flat(white), same(black), same(warm));
  check("grey on black", flat(black), same({120, 120, 120}), same(warm));
  check("nothing", flat(black), same(black), same(black));
  printf("colors: %d digits checked, %d wrong%s\n", checks, wrong, wrong ? ". FAILED" : "");
  return wrong ? 1 : 0;
}
