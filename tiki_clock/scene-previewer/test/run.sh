#!/bin/sh
# Checks that the clock's scene player and the previewer show the same thing. Nothing here talks to the clock.
# Usage: run.sh [SCENE ...]      Needs clang++ or c++, node, ffmpeg and gifsicle.
set -e
cd "$(dirname "$0")"
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
[ $# -gt 0 ] || set -- $(ls ../scenes)
build="c++ -std=c++17 -O1 -g -Wall -fsanitize=address,undefined -fno-sanitize-recover=all -I../../../src"
$build play_scene.cpp -o "$t/play" & play=$!
$build lights.cpp -o "$t/lights" & lights=$!
$build times.cpp -o "$t/times" & times=$!
$build colors.cpp -o "$t/colors" & colors=$!
python3 ../send_scene.py --pack-only "$t/packed" "$@"
wait $play; wait $lights; wait $times; wait $colors
"$t/times"
"$t/colors"
# All at once, as they don't depend on each other
jobs=
node lights.mjs "$t/lights" & jobs="$jobs $!"
for s in "$@"; do
  { { "$t/play" "$t/packed/$s" "$t/$s.out" && node compare.mjs "$t/packed/$s" "$t/$s.out"; } || { echo "$s FAILED"; exit 1; }; } & jobs="$jobs $!"
done
bad=0
for j in $jobs; do wait $j || bad=1; done
exit $bad
