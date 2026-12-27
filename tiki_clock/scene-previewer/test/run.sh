#!/bin/sh
# Checks that the clock's scene player and the previewer show the same thing. Nothing here talks to the clock.
# Usage: run.sh [SCENE ...]      Needs clang++ or c++, node, ffmpeg and gifsicle.
set -e
cd "$(dirname "$0")"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
[ $# -gt 0 ] || set -- $(ls ../scenes)
c++ -std=c++17 -O1 -g -Wall -fsanitize=address,undefined -fno-sanitize-recover=all -I../../../src play_scene.cpp -o "$t/play"
python3 ../send_scene.py --pack-only "$t/packed" "$@"
bad=0
for s in "$@"; do
  { "$t/play" "$t/packed/$s" "$t/out" && node compare.mjs "$t/packed/$s" "$t/out"; } || { echo "$s FAILED"; bad=1; }
done
exit $bad
