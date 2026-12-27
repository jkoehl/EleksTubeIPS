#ifndef SCENE_LIGHTS_H
#define SCENE_LIGHTS_H

#include <stdint.h>
#include <string.h>

// The LEDs' colors while a scene plays. Like SceneEngine.h, nothing in here needs the clock. The previewer has the
// same sums in timeline.mjs, so change both together.
//
// Zones 0 to 5 are the LEDs behind the tubes and 6 to 11 the underlight below each one, both from the left.

struct LightChange {
  enum Effect : uint8_t { STEADY, FLICKER, PULSE };
  uint32_t at;              // ms from the start of the scene
  uint16_t fade;            // ms, up to MAX_FADE
  uint16_t zones;           // A bit for each
  uint8_t rgb[3];
  uint8_t percent;
  Effect effect;
};

class SceneLights {
public:
  static const uint8_t ZONES = 12;
  static const uint16_t ALL_ZONES = (1 << ZONES) - 1;
  static const uint16_t MAX_FADE = 60000;     // Longer would overflow the sums

  void clear() { memset(zones, 0, sizeof(zones)); }

  // Starts a change at the time start, in ms on any clock, as long as get() uses the same one
  void apply(const LightChange &change, uint32_t start) {
    for (int z = 0; z < ZONES; z++) {
      if (!(change.zones & (1 << z))) continue;
      Zone &zone = zones[z];
      uint16_t now[CHANNELS];
      for (int c = 0; c < CHANNELS; c++) now[c] = value(zone, c, start);
      memcpy(zone.from, now, sizeof(now));
      for (int c = 0; c < 3; c++) zone.to[c] = change.rgb[c] * change.percent;
      zone.to[FLICKERING] = change.effect == LightChange::FLICKER ? 100 : 0;
      zone.to[PULSING] = change.effect == LightChange::PULSE ? 100 : 0;
      zone.start = start;
      zone.fade = change.fade;
    }
  }

  void get(uint8_t z, uint32_t ms, uint8_t rgb[3]) const {
    // In thousandths. Flicker goes down to half, and pulse to 40%.
    uint32_t level = 1000 - value(zones[z], FLICKERING, ms) * noise(z, ms) * 5 / 255 - value(zones[z], PULSING, ms) * wave(ms) * 6 / 1000;
    for (int c = 0; c < 3; c++) rgb[c] = value(zones[z], c, ms) * level / 100000;
  }

  // Which zones light an LED: all of a, or part of the one after it too, in 256ths. On the IPSTube gen3 the LEDs
  // go from left to right behind the tubes, then back from right to left underneath.
  static void locate(int led, int count, uint8_t &a, uint8_t &part) {
    part = 0;
    if (led < 6) {
      a = led;
      return;
    }
    int under = count - 6, fromLeft = under - 1 - (led - 6);
    int x = (2 * fromLeft + 1) * 768 / under - 128;
    if (x < 0) x = 0;
    if (x > 5 * 256) x = 5 * 256;
    a = 6 + x / 256;
    part = x % 256;
  }

private:
  enum { FLICKERING = 3, PULSING, CHANNELS };
  // Colors are 0 to 255 times a percentage, and effects a percentage, so they fade in and out too
  struct Zone { uint32_t start; uint16_t fade, from[CHANNELS], to[CHANNELS]; };
  Zone zones[ZONES] = {};

  static uint32_t value(const Zone &zone, int c, uint32_t ms) {
    uint32_t gone = ms - zone.start;
    if (gone >= zone.fade) return zone.to[c];
    return zone.from[c] + ((int32_t)zone.to[c] - zone.from[c]) * (int32_t)gone / zone.fade;
  }

  static uint32_t random(uint32_t step, uint32_t z) {
    uint32_t x = step * 374761393u + z * 668265263u;
    x = (x ^ (x >> 13)) * 1274126177u;
    return (x ^ (x >> 16)) & 255;
  }

  static uint32_t noise(uint32_t z, uint32_t ms) {
    uint32_t step = ms / 90, part = ms % 90;
    return (random(step, z) * (90 - part) + random(step + 1, z) * part) / 90;
  }

  // 0 to 1000 and back every 2 seconds
  static uint32_t wave(uint32_t ms) {
    uint32_t x = ms % 2000;
    if (x > 1000) x = 2000 - x;
    return x * x / 1000 * (3000 - 2 * x) / 1000;
  }
};

#endif // SCENE_LIGHTS_H
