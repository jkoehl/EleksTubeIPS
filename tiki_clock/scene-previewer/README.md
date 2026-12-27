# Scene previewer

Plays scenes for the six-tube clock on this Mac. Nothing here talks to the clock.

    python3 serve.py

It opens http://127.0.0.1:8137. Edit a scene's files and the page reloads by itself.

## Making a scene

Add a folder to `scenes` holding the pictures, the GIFs (all 135 x 240) and a `scene.txt`:

    name Volcano night
    length 23                                  # seconds, then it repeats
    0    tube 1  show shark.png                # a still
    0    tube 2  play tiki-animation.gif loop  # repeats until something else happens
    3    tube 4  play volcano-eruption.gif once
    4    tube 2  finish                        # stops at the end of the loop
    6    tube 4  freeze                        # stops right away

Tube 1 is the leftmost. File names can't have spaces.

- Every tube needs something at time 0.
- At most two GIFs can play at once.
- A GIF that stops leaves its last frame showing.
- Stills that change at the same time go one per frame (80 ms apart), in the order written.

### Lights

A scene can also set the LEDs behind the tubes and under the clock:

    0     lights all    ffc060 70%                       # a color in hex, without a #, and a brightness
    13.9  lights under  ff5018 45% fade 1.5              # takes 1.5 seconds to get there, 60 at most
    17.3  lights 5-6    ff2000 100% fade 0.3 flicker     # like fire. Or pulse, every 2 seconds

- `all` is every LED, `tubes` those behind the tubes, and `under` those underneath. `6` or `5-6` is the LEDs behind
  those tubes and the part underneath them. Colors underneath blend from one tube to the next.
- A scene with lights has to set all of them at time 0. One without leaves the LEDs to the clock's own pattern.
- There can be 64 `lights` lines.
- The LEDs page's Brightness and the clock's dimming still apply, and its Dark pattern keeps the LEDs off. Home
  Assistant's backlight control overrides scenes. Very bright scenes are dimmed to limit the current to about 1 A.

### Set times

The clock can show scenes at set times, such as on the hour, after a warning. Two optional lines are for that:

    climax 17.28       # seconds into the scene. This moment is at the set time, rather than the start
    warning ff2000     # the color the LEDs pulse in beforehand, instead of amber

During the warning, the tubes change one by one to what they show at time 0. The clock needs firmware with Scene Times,
as older firmware refuses these lines. The previewer checks them but doesn't show the warning.

"Checks" lists anything that breaks these rules, and any GIF that starts with a visible jump.
The load figures are calculated for 40 MHz screens and leave out reading and decoding time.

## The scenes here

There are two scenes, each at two frame rates. To change the artwork, edit the script and run it from the `source`
folder. It needs Playwright, Pillow, Google Chrome, ffmpeg and gifsicle.

| Folder | Frames a second | Size on the clock |
|---|---|---|
| `beach-to-volcano` | 12.5 | 3.15 MB |
| `beach-to-volcano-half` | 6.25 | 1.88 MB |
| `octopus-family-full` | 12.5 | 3.12 MB |
| `octopus-family` | 6.25 | 1.85 MB |

An 8 MB clock has room for both scenes at half rate. With only two clock faces and no slide show, one of them can
be at the full rate. `octopus-family-full` is compressed a little more than the others so that it fits.

The beach is drawn by `../source/scene_beach.py`:

    python3 scene_beach.py /tmp/beach
    ../scene-previewer/pack_scene.sh /tmp/beach ../scene-previewer/scenes/beach-to-volcano 12.5
    python3 scene_beach.py /tmp/beach-half --half
    ../scene-previewer/pack_scene.sh /tmp/beach-half ../scene-previewer/scenes/beach-to-volcano-half 6.25

At half rate, `tiki-dusk` is packed by itself with a compression of 75, and `octopus-play` and `octopus-hide` with 55,
so that the scene fits next to `octopus-family-full`. The torches are blown out by four stills, as the volcano and its lava are using both GIFs.

The octopus is drawn by `../source/scene_octopus.py`, which moves the artwork in `fam.py`:

    python3 scene_octopus.py /tmp/octopus-full --full
    ../scene-previewer/pack_scene.sh /tmp/octopus-full ../scene-previewer/scenes/octopus-family-full 12.5 75
    python3 scene_octopus.py /tmp/octopus
    ../scene-previewer/pack_scene.sh /tmp/octopus ../scene-previewer/scenes/octopus-family 6.25

The laugh is three frames, packed by itself with 8.33 frames a second for both versions:

    ../scene-previewer/pack_scene.sh /tmp/octopus-laughs ../scene-previewer/scenes/octopus-family 8.33
    ../scene-previewer/pack_scene.sh /tmp/octopus-laughs ../scene-previewer/scenes/octopus-family-full 8.33

It laughs after each ride rather than during it, as the rides use both GIFs. Laughing with stills was tried, and the two
halves of its mouth were visibly out of step on the clock. A GIF that's frozen right after it starts is a way to show its
first frame without storing another picture. The checks say that tubes 3 and 4 jump, which is it starting and stopping
laughing.

## Sending scenes to the clock

`send_scene.py` checks a scene, packs its stills as one-frame GIFs, sends it over Wi-Fi and checks each file
arrived intact. The clock needs the firmware with the Scene display.

    python3 send_scene.py octopus-family beach-to-volcano-half
    python3 send_scene.py --list
    python3 send_scene.py --delete octopus-family

A scene with the same name is replaced. Nothing is changed if there isn't room. The clock stops playing scenes
while they're being sent.
