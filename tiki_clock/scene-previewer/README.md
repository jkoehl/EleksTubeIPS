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

"Checks" lists anything that breaks these rules, and any GIF that starts with a visible jump.
The load figures are calculated for 40 MHz screens and leave out reading and decoding time.

## The scenes here

There are two scenes, each at two frame rates. To change the artwork, edit the script and run it from the `source`
folder. It needs Playwright, Pillow, Google Chrome, ffmpeg and gifsicle.

| Folder | Frames a second | Size on the clock |
|---|---|---|
| `beach-to-volcano` | 12.5 | 3.08 MB |
| `beach-to-volcano-half` | 6.25 | 1.84 MB |
| `octopus-family-full` | 12.5 | 3.12 MB |
| `octopus-family` | 6.25 | 1.76 MB |

An 8 MB clock has room for both scenes at half rate. With only two clock faces and no slide show, one of them can
be at the full rate. `octopus-family-full` is compressed a little more than the others so that it fits.

The beach is drawn by `../source/scene_beach.py`:

    python3 scene_beach.py /tmp/beach
    ../scene-previewer/pack_scene.sh /tmp/beach ../scene-previewer/scenes/beach-to-volcano 12.5
    python3 scene_beach.py /tmp/beach-half --half
    ../scene-previewer/pack_scene.sh /tmp/beach-half ../scene-previewer/scenes/beach-to-volcano-half 6.25

The octopus is drawn by `../source/scene_octopus.py`, which moves the artwork in `fam.py`:

    python3 scene_octopus.py /tmp/octopus-full --full
    ../scene-previewer/pack_scene.sh /tmp/octopus-full ../scene-previewer/scenes/octopus-family-full 12.5 55
    python3 scene_octopus.py /tmp/octopus
    ../scene-previewer/pack_scene.sh /tmp/octopus ../scene-previewer/scenes/octopus-family 6.25

## Sending scenes to the clock

`send_scene.py` checks a scene, packs its stills as one-frame GIFs, sends it over Wi-Fi and checks each file
arrived intact. The clock needs the firmware with the Scene display.

    python3 send_scene.py octopus-family beach-to-volcano-half
    python3 send_scene.py --list
    python3 send_scene.py --delete octopus-family

A scene with the same name is replaced. Nothing is changed if there isn't room. The clock stops playing scenes
while they're being sent.
