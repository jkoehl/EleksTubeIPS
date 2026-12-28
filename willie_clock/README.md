# Steamboat Willie

A theme made from the 1928 film *Steamboat Willie*, which has been in the public domain in the US since 2024. Other
countries differ. It uses the film's own frames, so only that early black and white Mickey, not later versions, which may
still be protected. "Mickey Mouse" is still a Disney trademark. This isn't made or endorsed by Disney.

- `sets`: `steamboat_willie` (clock face), `steamboat_weather` (weather icons, drawn to match) and `steamboat_slides` (slide show, three pictures of two tubes each)
- The scene is `../tiki_clock/scene-previewer/scenes/steamboat-willie`: 35 seconds, 12.5 frames a second, 4.24 MB on the clock. A film frame is two tubes wide.
- `theme.json`: the sets, scene and settings, which `tools/theme.mjs` puts on the clock. It removes scenes that aren't in the theme.

        node tools/theme.mjs willie_clock --plan     # says what would change
        node tools/theme.mjs willie_clock

To make it again, get [the film](https://commons.wikimedia.org/wiki/File:Steamboat_Willie_(1928)_by_Walt_Disney.webm). It
needs ffmpeg, gifsicle, Playwright, Pillow and Chrome. From `source`:

    python3 scene.py film.webm ../../tiki_clock/scene-previewer/scenes/steamboat-willie
    python3 sets.py film.webm /tmp/sets
    python3 ../../tools/pack_images.py -o ../sets/steamboat_willie.tar.gz /tmp/sets/face
    python3 ../../tools/pack_images.py -o ../sets/steamboat_weather.tar.gz /tmp/sets/weather
    python3 ../../tools/pack_images.py -o ../sets/steamboat_slides.tar.gz /tmp/sets/slides
