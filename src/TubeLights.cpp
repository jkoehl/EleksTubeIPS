#include "TubeLights.h"
#include "Backlights.h"
#include "IPSClock.h"
#include "TFTs.h"
#include <new>

TubeLights tubeLights;

// The digits have to be first, as what they share is worked out from them
const char *const TubeLights::names[PICTURES] = { "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "colon", "am", "pm", "space" };
static const uint8_t DIGITS = 10, COLON = 10;

static const uint8_t fromLeft[NUM_DIGITS] = { HOURS_TENS, HOURS_ONES, MINUTES_TENS, MINUTES_ONES, SECONDS_TENS, SECONDS_ONES };

bool TubeLights::matching() {
  return Backlights::getLEDPattern().value == Backlights::match;
}

void TubeLights::showing(uint8_t digit, const char *name) {
  strlcpy(tubes[digit].name, *name != 0 ? name : "space", sizeof(tubes[digit].name));
}

void TubeLights::showing(uint8_t digit, const uint16_t *pixels) {
  if (!matching()) {
    return;
  }
  static PictureColor::Summary summary, nothing;    // Not on the stack, which is small
  PictureColor::summarize(pixels, TFT_WIDTH, TFT_HEIGHT, summary);
  tubes[digit].name[0] = 0;
  tubes[digit].color.lit = PictureColor::pick(summary, nothing, tubes[digit].color.rgb);
}

void TubeLights::showing(uint16_t color) {
  for (Tube &tube : tubes) {
    tube.name[0] = 0;
    tube.color = { { (uint8_t)((color >> 11) * 255 / 31), (uint8_t)((color >> 5 & 63) * 255 / 63), (uint8_t)((color & 31) * 255 / 31) }, color != 0 };
  }
  if (matching()) {
    update();
  }
}

bool TubeLights::loop() {
  bool started = matching() && !wasMatching;
  wasMatching = matching();
  if (!wasMatching) {
    delete[] summaries;
    summaries = NULL;
    if (studied < PICTURES) {
      studied = 0;
    }
    return false;
  }

  if (studied < PICTURES) {
    if (studied == 0) {
      delete[] summaries;
      summaries = new (std::nothrow) PictureColor::Summary[PICTURES];
    }
    if (summaries == NULL) {
      return started;     // No memory for now, so try again
    }

    PictureColor::Summary &summary = summaries[studied];
    if (tfts->readFacePicture(names[studied])) {
      PictureColor::summarize((const uint16_t*)StaticSprite::output_buffer, TFT_WIDTH, TFT_HEIGHT, summary);
    } else {
      memset(&summary, 0, sizeof(summary));     // Not every clock face has them all
    }

    if (++studied == PICTURES) {
      static PictureColor::Summary common;
      PictureColor::findCommon(summaries, DIGITS, common);
      for (int i = 0; i < PICTURES; i++) {
        face[i].lit = PictureColor::pick(summaries[i], common, face[i].rgb);
      }
      faceKnown = true;
      delete[] summaries;
      summaries = NULL;
    }
  }

  update();
  return started;
}

TubeLights::Color TubeLights::faceColor(uint8_t digit) {
  const char *name = tubes[digit].name;
  // It blinks, but its light doesn't
  if (digit == MINUTES_TENS && strcmp(name, "space") == 0 && IPSClock::getTimeOrDate().value == IPSClock::TIME
      && IPSClock::getFourDigitDisplay().value != IPSClock::SIX) {
    return face[COLON];
  }
  for (int i = 0; i < PICTURES; i++) {
    if (strcmp(name, names[i]) == 0) {
      return face[i];
    }
  }
  return Color();
}

void TubeLights::update() {
  Color colors[NUM_DIGITS];
  for (int i = 0; i < NUM_DIGITS; i++) {
    const Tube &tube = tubes[fromLeft[i]];
    if (tube.name[0] != 0 && !faceKnown) {
      return;
    }
    colors[i] = tube.name[0] != 0 ? faceColor(fromLeft[i]) : tube.color;
  }

  for (int i = 0; i < NUM_DIGITS; i++) {
    // An empty tube has the color of the nearest one that isn't, so there's no gap in the light
    Color color = colors[i];
    for (int d = 1; d < NUM_DIGITS && !color.lit; d++) {
      if (i + d < NUM_DIGITS && colors[i + d].lit) {
        color = colors[i + d];
      } else if (i - d >= 0) {
        color = colors[i - d];
      }
    }

    uint32_t value = color.lit ? 1 << 24 | color.rgb[0] << 16 | color.rgb[1] << 8 | color.rgb[2] : 0;
    if (value == shownColors[i]) {
      continue;
    }
    shownColors[i] = value;

    LightChange change = {};
    change.fade = FADE;
    change.zones = (1 | 1 << NUM_DIGITS) << i;
    if (color.lit) {
      memcpy(change.rgb, color.rgb, sizeof(change.rgb));
    }
    change.percent = LEVEL;
    portENTER_CRITICAL(&mux);
    lights.apply(change, millis());
    portEXIT_CRITICAL(&mux);
  }
}

void TubeLights::get(uint8_t colors[SceneLights::ZONES][3], bool byDigit) {
  uint32_t now = millis();
  portENTER_CRITICAL(&mux);
  for (int z = 0; z < SceneLights::ZONES; z++) {
    lights.get(z, now, colors[byDigit && z < NUM_DIGITS ? fromLeft[z] : z]);
  }
  portEXIT_CRITICAL(&mux);
}
