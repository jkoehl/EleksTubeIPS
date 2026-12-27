#ifndef PICTURE_COLOR_H
#define PICTURE_COLOR_H

#include <stdint.h>
#include <string.h>

// Picks a color for the LEDs that matches a picture. Nothing in here needs the clock, or knows about any clock face.
//
// The pictures of a clock face usually have something in common, such as a frame or a shelf, which can be more
// colorful than the digit. So each picture is compared with the rest of its set, and what they share counts for less.

class PictureColor {
public:
  static const uint8_t HUES = 24;

  // What's in a picture. Hues count by how vivid they are, times how much there is of them.
  struct Summary {
    uint32_t hue[HUES];
    uint32_t white;           // And grey, by how bright it is
    uint8_t mean[HUES][3];    // The average color of each hue
  };

  // The pixels are RGB565 with the bytes swapped, as sprites have them. Looks at every other one, each way.
  static void summarize(const uint16_t *pixels, int width, int height, Summary &summary) {
    uint32_t sums[HUES][3];
    memset(sums, 0, sizeof(sums));
    memset(&summary, 0, sizeof(summary));

    for (int y = 0; y < height; y += 2) {
      const uint16_t *row = pixels + y * width;
      for (int x = 0; x < width; x += 2) {
        uint16_t pixel = row[x] >> 8 | row[x] << 8;
        int r = (pixel >> 11) * 255 / 31, g = (pixel >> 5 & 63) * 255 / 63, b = (pixel & 31) * 255 / 31;
        int most = r > g ? r : g, least = r < g ? r : g;
        if (b > most) most = b;
        if (b < least) least = b;
        int vivid = most - least;
        if (vivid < 32 || vivid * 4 < most) {
          if (most >= 48) summary.white += most;
          continue;
        }
        int hue = hueOf(r, g, b, most, vivid);
        summary.hue[hue] += vivid;
        sums[hue][0] += r * vivid;
        sums[hue][1] += g * vivid;
        sums[hue][2] += b * vivid;
      }
    }
    for (int i = 0; i < HUES; i++) {
      for (int c = 0; c < 3 && summary.hue[i] > 0; c++) summary.mean[i][c] = sums[i][c] / summary.hue[i];
    }
  }

  // What nearly all of a set have at least this much of. One or two may lack it.
  static void findCommon(const Summary *set, int count, Summary &common) {
    memset(&common, 0, sizeof(common));
    if (count < 4) return;      // Too few to tell
    for (int i = 0; i < HUES; i++) {
      uint32_t low[3] = { UINT32_MAX, UINT32_MAX, UINT32_MAX };   // The lowest first
      for (int n = 0; n < count; n++) {
        uint32_t value = set[n].hue[i];
        for (int k = 0; k < 3; k++) {
          if (value < low[k]) { uint32_t was = low[k]; low[k] = value; value = was; }
        }
      }
      common.hue[i] = low[count < 8 ? 1 : 2];
    }
  }

  // Returns false if the picture is as good as black
  static bool pick(const Summary &summary, const Summary &common, uint8_t rgb[3]) {
    uint32_t shared = 0, all = summary.white, own[HUES], left = 0;
    for (int i = 0; i < HUES; i++) {
      shared += summary.hue[i];
      // Twice, as a thin digit such as a 1 lets more of what's behind it show than the others do
      left += own[i] = less(summary.hue[i], 2 * common.hue[i]);
    }
    all += shared;
    if (all < 8000) return false;

    // Its own colors if it has enough of them, or those it shares, and otherwise it's black and white. White counts
    // for less, as a white background is much brighter than what's on it.
    if (left < all / 16) {
      if (shared < all / 16) {
        rgb[0] = 255; rgb[1] = 190; rgb[2] = 120;   // Warm white
        return true;
      }
      memcpy(own, summary.hue, sizeof(own));
    }

    // The strongest hue, together with its neighbors, as shading spreads a color over a few
    int best = 0;
    uint32_t most = 0;
    for (int i = 0; i < HUES; i++) {
      uint32_t near = own[(i + HUES - 1) % HUES] + own[i] + own[(i + 1) % HUES];
      if (near > most) { most = near; best = i; }
    }

    uint32_t sum[3] = { 0, 0, 0 }, high = 1;
    for (int i = best - 1; i <= best + 1; i++) {
      int hue = (i + HUES) % HUES;
      for (int c = 0; c < 3; c++) sum[c] += (own[hue] * 255ULL / most) * summary.mean[hue][c];
    }
    for (int c = 0; c < 3; c++) if (sum[c] > high) high = sum[c];
    for (int c = 0; c < 3; c++) rgb[c] = sum[c] * 255ULL / high;    // Brightness is up to the LEDs
    return true;
  }

private:
  static uint32_t less(uint32_t a, uint32_t b) { return a > b ? a - b : 0; }

  static int hueOf(int r, int g, int b, int most, int vivid) {
    int sixth = HUES / 6, hue;    // In 256ths
    if (most == r) hue = (g - b) * sixth * 256 / vivid;
    else if (most == g) hue = (b - r) * sixth * 256 / vivid + 2 * sixth * 256;
    else hue = (r - g) * sixth * 256 / vivid + 4 * sixth * 256;
    return ((hue + 128 + HUES * 256) / 256) % HUES;
  }
};

#endif // PICTURE_COLOR_H
