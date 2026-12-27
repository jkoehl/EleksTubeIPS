# Tiki clock

Artwork and tools for a tiki bar IPSTube.

- `clock-faces`: sets to upload on the Files page. `tiki_mugs_bold`, `tiki_bamboo_bold`, `tiki_mugs` and `tiki_bamboo` are clock faces, `octopus` is a slide show
- `scene-previewer`: scenes for the Scene display, a previewer, and a command that sends them to the clock
- `source`: the scripts that draw the scenes and the bold clock faces

The bold faces are for reading across a room. Their backgrounds are black or nearly black, as dark blue looks bright on
the clock. In `tiki_mugs_bold` each number is itself a mug. To draw one again, with Playwright, Pillow and Chrome:

    python3 tiki_clock/source/dial_mugs.py /tmp/mugs
    python3 tools/pack_images.py -o tiki_clock/clock-faces/tiki_mugs_bold.tar.gz /tmp/mugs/*.bmp
