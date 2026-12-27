#ifndef SCENE_TIMES_H
#define SCENE_TIMES_H

#include <stdint.h>

// When scenes are shown at set times, such as on the hour. Like SceneEngine.h, nothing in here needs the clock.

class SceneTimes {
public:
  enum Step { NOTHING, WARN, START };

  static const int32_t GRACE = 5000;            // ms. A show that can't start by then is left out, as a late one is odd
  static const uint32_t MOST_CLIMAX = 300000;   // ms, so shows can't get out of order

  // Minutes between shows. They have to fit the hour, so there's always one on the hour.
  static bool valid(uint8_t every) { return every >= 10 && every <= 60 && 60 % every == 0; }

  // Call it often, with the local time. A show starts early enough for its climax to be at the set time, and climax
  // is that many ms for the scene on the hour, then for the ones in between. Says START once for each show.
  Step check(uint8_t hour, uint32_t msIntoHour, uint8_t every, const uint32_t climax[2], uint32_t warningMs) {
    int32_t now = msIntoHour, start;
    int minute = -every;
    do {
      minute += every;
      uint32_t early = climax[minute % 60 == 0 ? 0 : 1];
      start = minute * 60000 - (int32_t)(early < MOST_CLIMAX ? early : MOST_CLIMAX);
    } while (start + GRACE <= now);

    // The same number for a time whether it's reckoned from the hour before or its own
    int newShow = (hour * 60 + minute) % (24 * 60);
    if (newShow != show) {
      show = newShow;
      started = false;
    }
    wait = start - now;

    if (wait <= 0) {
      if (started) return NOTHING;
      started = true;
      return START;
    }
    return wait <= (int32_t)warningMs ? WARN : NOTHING;
  }

  // About the show that check() was about
  bool onHour() const { return show % 60 == 0; }
  uint8_t showHour() const { return show / 60; }    // The hour of its set time, not of its start
  uint8_t showMinute() const { return show % 60; }
  int32_t untilStart() const { return wait; }       // ms

private:
  int show = -1;    // Minutes into the day
  bool started = false;
  int32_t wait = 0;
};

#endif // SCENE_TIMES_H
