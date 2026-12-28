# Tiki clock

Artwork and tools for a tiki bar IPSTube.

- `clock-faces`: sets to upload on the Files page. `tiki_mugs_bold`, `tiki_bamboo_bold`, `tiki_mugs` and `tiki_bamboo` are clock faces, `octopus` is a slide show
- `scene-previewer`: scenes for the Scene display, a previewer, and a command that sends them to the clock
- `source`: the scripts that draw the scenes and the bold clock faces
- `theme.json`: the whole tiki theme, which is the bold clock faces, both scenes that go on the clock, and the settings for lights, colors and shows

To switch the clock between this theme and [Steamboat Willie](../willie_clock/README.md), from the top of the repo:

    node tools/theme.mjs tiki_clock --plan       # says what would change
    node tools/theme.mjs tiki_clock
    node tools/theme.mjs willie_clock

A switch replaces the scenes, and puts those settings back to what `theme.json` says. So if you change the lights or
Scene Times on the clock and want to keep it, change `theme.json` too. Other settings, such as the display hours, are left alone.

The bold faces are for reading across a room. Their backgrounds are black or nearly black, as dark blue looks bright on
the clock. In `tiki_mugs_bold` each number is itself a mug. To draw one again, with Playwright, Pillow and Chrome:

    python3 tiki_clock/source/dial_mugs.py /tmp/mugs
    python3 tools/pack_images.py -o tiki_clock/clock-faces/tiki_mugs_bold.tar.gz /tmp/mugs/*.bmp
