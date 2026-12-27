// Goes through days of shows at set times, checking when each warning and start comes
#include "SceneTimes.h"
#include <initializer_list>
#include <stdio.h>
#include <stdlib.h>

static int checks = 0;
static void expect(bool ok, const char *what, long at) {
  checks++;
  if (!ok) { printf("times: %s at %ld ms. FAILED\n", what, at); exit(1); }
}

static const long DAY = 24 * 3600000L, STEP = 200;    // ms

static SceneTimes::Step at(SceneTimes &times, long ms, int every, const uint32_t *climax, uint32_t warning) {
  ms %= DAY;
  return times.check(ms / 3600000, ms % 3600000, every, climax, warning);
}

int main() {
  const uint32_t climaxes[][2] = { {0, 0}, {17280, 0}, {0, 17280}, {3000, 4999}, {5000, 5001}, {300000, 0}, {600000, 600000} };
  for (int every : {10, 15, 20, 30, 60}) for (auto &climax : climaxes) for (uint32_t warning : {0, 5000, 60000, 300000}) {
    SceneTimes times;
    long shows = 0, warnedFrom = -1, last = 0;
    // A day, from half past midnight
    for (long ms = 1830000; ms < 1830000 + DAY; ms += STEP) {
      SceneTimes::Step step = at(times, ms, every, climax, warning);
      if (step == SceneTimes::NOTHING) { expect(warnedFrom < 0, "a warning without a show", ms); continue; }
      if (step == SceneTimes::WARN) { if (warnedFrom < 0) warnedFrom = ms; continue; }
      uint32_t early = climax[times.onHour() ? 0 : 1];
      if (early > 300000) early = 300000;
      long set = ms + early;
      expect(set % (every * 60000L) < STEP, "a show at the wrong time", ms);
      expect(times.onHour() == (set % 3600000 < STEP), "the wrong kind of show", ms);
      expect(times.showMinute() == set / 60000 % 60, "the wrong minute", ms);
      expect(times.showHour() == set / 3600000 % 24, "the wrong hour", ms);
      if (shows > 0 && warning > 0) {
        // It can't begin until it's too late for the show before
        long most = ms - last - SceneTimes::GRACE;
        if (most > (long)warning) most = warning;
        expect(labs(ms - warnedFrom - most) <= 2 * STEP, "a warning of the wrong length", ms);
      }
      expect((warnedFrom >= 0) == (warning > 0) || shows == 0, "a warning missing", ms);
      warnedFrom = -1;
      last = ms;
      shows++;
    }
    expect(labs(shows - 24 * 60 / every) <= 1, "the wrong number of shows", shows);
  }

  // Held up for a while, it starts late or not at all
  const uint32_t none[2] = {0, 0};
  SceneTimes late;
  at(late, 3590000, 30, none, 0);
  expect(at(late, 3604900, 30, none, 0) == SceneTimes::START, "no late start", 3604900);
  SceneTimes tooLate;
  at(tooLate, 3590000, 30, none, 0);
  expect(at(tooLate, 3605000, 30, none, 0) == SceneTimes::NOTHING, "a start that's too late", 3605000);

  // When the clocks go back, the same time comes round again
  SceneTimes back;
  expect(at(back, 3600000, 60, none, 0) == SceneTimes::START, "no show at 1:00", 0);
  at(back, 7199000, 60, none, 0);
  expect(at(back, 3600000, 60, none, 0) == SceneTimes::START, "no show at the second 1:00", 0);

  // Changing how often they are changes the next show right away, whenever it's done
  const int choices[] = {60, 30, 15, 10};
  for (long ms = 0; ms < DAY; ms += 7000) for (int before : choices) for (int after : choices) {
    SceneTimes changed;
    at(changed, ms, before, none, 60000);
    at(changed, ms, after, none, 60000);
    long most = after * 60000L, next = (ms / most + (ms % most < SceneTimes::GRACE ? 0 : 1)) * most;
    expect(changed.showHour() * 60 + changed.showMinute() == next / 60000 % (24 * 60), "the old next show", ms);
  }

  for (int every = 0; every < 256; every++)
    expect(SceneTimes::valid(every) == (every == 10 || every == 12 || every == 15 || every == 20 || every == 30 || every == 60), "a bad choice", every);
  printf("times: %d checks of when shows are, all right\n", checks);
}
