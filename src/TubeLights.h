#ifndef TUBE_LIGHTS_H
#define TUBE_LIGHTS_H

#include <Arduino.h>
#include "GLOBAL_DEFINES.h"
#include "PictureColor.h"
#include "SceneLights.h"

// The Match Tubes pattern: the LEDs behind and below each tube in the color of what's on it. It works out the colors
// of each clock face from its pictures, so it doesn't have to know about any of them.
class TubeLights {
public:
  // For the clock task, holding memMutex
  void showing(uint8_t digit, const char *name);      // A picture of the clock face
  void showing(uint8_t digit, const uint16_t *pixels);  // Anything else, such as the weather, as a sprite has it
  void showing(uint16_t color);                       // The same on every tube, in RGB565
  void faceChanged() { studied = 0; }
  // Studies a clock face, using the display buffer, a picture each time. Returns true if the displays have to be
  // drawn again, as what they show wasn't looked at while another pattern was on.
  bool loop();

  // For the LEDs' task. Zones as in SceneLights, or if byDigit, the first six in the order of the digits' numbers.
  void get(uint8_t colors[SceneLights::ZONES][3], bool byDigit);

private:
  static const uint8_t PICTURES = 14;
  static const char *const names[PICTURES];
  static const uint8_t LEVEL = 60;      // %, so that a show and its warning stand out
  static const uint16_t FADE = 1500;    // ms

  struct Color { uint8_t rgb[3]; bool lit; };
  struct Tube { char name[16]; Color color; };        // The name is empty if it isn't from the clock face

  bool matching();
  void update();
  Color faceColor(uint8_t digit);

  Tube tubes[NUM_DIGITS] = {};
  Color face[PICTURES] = {};
  bool faceKnown = false;
  uint8_t studied = 0;                  // Pictures of the clock face so far
  PictureColor::Summary *summaries = NULL;
  bool wasMatching = false;
  uint32_t shownColors[NUM_DIGITS] = {};

  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  SceneLights lights;
};

extern TubeLights tubeLights;

#endif // TUBE_LIGHTS_H
