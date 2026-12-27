#!/bin/sh
# Turns drawn frames into a scene's GIFs and stills. Usage: pack_scene.sh FRAMES_DIR SCENE_DIR [FRAMES_A_SECOND [COMPRESSION]]
# COMPRESSION is 35 if left out. More makes smaller files with more specks.
# Needs ffmpeg and gifsicle.
set -e
for d in "$1"/*/; do
  n=$(basename "$d")
  if [ "$n" = stills ]; then cp "$d"*.png "$2/"; continue; fi
  ( ffmpeg -y -v error -framerate "${3:-12.5}" -i "$d%03d.png" -filter_complex "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 "$1/$n.raw.gif"
    gifsicle -O3 --lossy="${4:-35}" "$1/$n.raw.gif" -o "$2/$n.gif"; rm "$1/$n.raw.gif" ) &
done
wait
