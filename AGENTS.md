# Notes for coding agents

A personal, **public** fork of judge2005/EleksTubeIPS for one clock: an IPSTube gen3 (ESP32-S3, 8 MB flash, no
PSRAM, six 135x240 displays) in a tiki bar. The fork adds fixed slide show pictures, auto-switch and scenes.
`docs/user-guide.md` says what the features do. `tiki_clock/` has the artwork, scenes and scene tools. `willie_clock/` has a
second theme, from the public domain film Steamboat Willie, and `tools/theme.mjs` switches the clock between themes.

## Rules from the owner

- Ask before anything that writes to the clock (flashing, sending or deleting files, changing settings), naming the
  exact action. Before flashing, save a full backup outside the repo and verify it.
- Ask before pushing. `upstream` is pull only. Work on a branch and keep `main` the same as upstream.
- Never commit flash backups, Wi-Fi details or API keys. The cartoon family artwork is fine to publish.
- New features are off or neutral by default, so stock behaviour doesn't change.
- Say what was tested on the real clock, what was only compiled or simulated, and what is a guess. Explain firmware
  steps in plain language.

## Build and flash

    CI=1 pio run -e ipstube_gen3
    esptool --chip esp32s3 -p PORT -b 921600 read-flash 0 0x800000 BACKUP.bin       # then verify-flash 0 BACKUP.bin
    esptool --chip esp32s3 -p PORT -b 921600 write-flash 0x10000 .pio/build/ipstube_gen3/firmware.bin

- Flash only the app, at 0x10000. That keeps the settings and files. `uploadfs` would erase every face and scene.
- Editing `platformio.ini` makes PlatformIO wipe `.pio/build`, so keep a copy of any firmware you still need.
- The clock is at `http://ipstubegen3.local`. It mustn't be exposed to the internet.

## Things that aren't obvious

- **Settings** are stored by position. New groups go last in `configSetRoot` (`src/main.cpp`), and existing groups
  never change, or stored settings are lost. See `upgradeEEPROM()`.
- **Web pages:** settings pages such as `clock.html` are built into the firmware, but `app.html` is in the file system,
  so avoid changing it. `clock.html` has CRLF line endings. `node server.js` in `web` previews the pages.
- **Display modes** are `IPSClock::TimeOrDate`. A new one also needs `updateDisplays()`, the buttons (`nextDisplay()`),
  `autoSwitchDisplays()`, `clock.html` and `src/mqttBroker.cpp`.
- **Memory:** there's one big buffer, `StaticSprite::output_buffer`. Drawing, scenes (it holds both GIFs' canvases) and
  the weather's TLS all use it. Only draw from the clock task, holding `memMutex`.
- **Uptime:** compare times as `millis() - then > gap`, so they survive the counter wrapping after 49 days.

## Scenes

- `src/GifDecoder.h`, `src/SceneEngine.h` (script and timeline) and `src/SceneLights.h` (the LEDs) don't need the clock, so test them on a computer.
  `src/ScenePlayer.cpp` connects them to the displays, files, settings and web server.
- `tiki_clock/scene-previewer/timeline.mjs` plays by the same rules in a browser. Change both together, then run
  `tiki_clock/scene-previewer/test/run.sh`, which compares every screen.
- The script format, frame rates, sizes and how to redraw or send scenes are in `tiki_clock/scene-previewer/README.md`.
- The 34 LEDs are one string: 6 behind the tubes from left to right, then 28 underneath from right to left. Seen on the
  real clock. `Backlights.h` says the opposite about the first 6, which is for other clocks.
- The clock task starts each change of the lights, and the LEDs' own task works out the fades, so drawing can't hold
  them up. They stay as they are between plays, and `ScenePlayer::stop()` gives them back to the usual pattern.

- `src/SceneTimes.h` works out when shows at set times start, and `updateSceneTimes()` in `src/main.cpp` runs them. It
  mustn't be held up by the weather, so `ScenePlayer::waitForGap()` also waits while a show is near.
- Tubes that show the warning's pictures are "covered" (`TFTs::setCovered()`), so digits and the weather leave them alone.
  The "Next Show" notice and the countdown are captions that `TFTs::showDigit()` draws over the AM/PM picture.
- Anything that reads a scene's files has to call `ScenePlayer::borrow()` first, so they aren't deleted meanwhile.

- **Match Tubes** (`src/TubeLights.cpp`) studies a clock face when it changes, one picture each time round the clock task.
  `src/PictureColor.h` picks the colors and doesn't need the clock. It mustn't be tuned for any one clock face: the owner
  wants it to work with all of them, so try changes on everything in `more_faces` and `data/ips/faces`.

Decisions:

- At most two GIFs at once, and stills change 80 ms apart, because that's what the clock can draw in time.
- Scenes are sent file by file rather than as a `.tar.gz`, which would need twice the space.
- Auto-switch counts plays of a scene, not seconds, so a scene always finishes. The weather waits for a gap between scenes.
- With set times on, auto-switch leaves scenes out, so they stay an event. A show more than 5 seconds late is left out.
- Half rate (6.25 frames a second) is the default for scenes, for space. The octopus gains the most from full rate.
- Dial rotation was dropped, as faces can be changed by hand.

`/scene_list` reports how playback is going: `slowest` (ms) and `late` (steps over 80 ms) for the latest play, and the
lowest `stack` and `heap` seen. About 225 ms for `slowest` is normal, as a scene starts by drawing all six displays.

## Open, as of 2026-12-27

- Scene Times (warning, set times, replays) was flashed on 2026-12-27, with both scenes sent again for their `climax` and
  `warning` lines. One show was followed over the web socket: the beach played twice and the clock went back to the time.
  Its end puts the eruption within about half a second of the set time. `slowest` 225 ms, `late` 3, 3.1 KB of stack and
  103 KB of heap. Nobody has reported yet how the warning looks, or whether changing a tube makes the clock stutter.
- The "Next Show" notice and countdown over AM/PM were flashed later the same day. The next show started within 0.2
  seconds of when it should, with 3.1 KB of stack and 104 KB of heap. The
  owner has seen "Next Show" follow a change to the set times.
- The clock was flashed once more before the push, so it has the same firmware as this branch.
- Match Tubes was flashed on 2026-12-27, and the owner turned it on. After 16 minutes and a show there were no errors,
  with 3.0 KB of stack and 108 KB of heap. The colors were checked on a computer for every clock face in the repo, but
  nobody has reported how they look on the real LEDs. Clocks with six LEDs are untested.
- Scene lights were flashed on 2026-12-27 and both scenes play with them, but nobody has reported how they look yet.
- Measured over four plays soon after that flash, with no errors: at least 3.1 KB of the clock task's stack spare (it now
  has 6144 bytes; 5000 left 1.1 KB) and 105 KB of heap, steady over the last three. `slowest` was 220 to 226 ms. `late`
  was 2 and 3 for `octopus-family-full`, and 4 for `beach-to-volcano-half`, or 8 when asking `/scene_list` every 2
  seconds, so ask rarely. There's no figure for the volcano without lights to compare with.
- The clock hasn't been watched for long. Check `heap`, `stack` and uptime after a day. The LED task's stack (2048 bytes)
  isn't reported.
- The weather key was refused (401), so updating the weather between scenes is untested on the clock.
- The Steamboat Willie theme was put on the clock with `tools/theme.mjs` on 2026-12-27, and every scene file was read back
  intact. Tiki was then put back the same way: its scenes, sets and settings matched the copy saved outside the repo in
  `tiki-clock-backup/tiki-theme-2026-12-27`, and shows have played since. There was 53 KB more free space than before the
  switch, and the reason isn't known. The owner called Willie "ok for now as a test".
- `tiki_clock/theme.json` is the same tiki theme made from the repo's own files. Its packed scenes and sets are identical to
  that copy, but it was only sent to a pretend clock. Its Scene Times are newer: the owner put the volcano on the hour. It leaves out settings that aren't about looks or shows, such as display hours.
- `theme.mjs` uploads with curl, as the clock dropped an upload from Node's `fetch()`. The reason isn't known.
