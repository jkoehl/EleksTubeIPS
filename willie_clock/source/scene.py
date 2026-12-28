"""Cuts the Steamboat Willie scene from the 1928 film, which is in the public domain in the US. A film frame is two tubes
wide. Usage: python3 scene.py FILM SCENE_DIR. Needs ffmpeg and gifsicle. FILM is Wikimedia Commons'
"Steamboat Willie (1928) by Walt Disney.webm", 1296x1080. scene.txt has the matching times."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
FPS, LOSSY = 12.5, 90
# Name: first tube, start in the film, seconds, left edge of the 1215 pixels used
CLIPS = {'boat': (1, 15.0, 4.8, 40), 'wheel': (3, 26.4, 4.8, 40), 'minnie': (5, 178.8, 2.4, 40), 'cord': (3, 37.0, 2.4, 40),
         'whistles': (5, 39.6, 5.6, 40), 'goat': (1, 255.2, 5.6, 40), 'teeth': (3, 385.5, 5.6, 0)}
# Silver grey, slightly warm. Darker than the film, as greys look bright on the clock
LOOK = ("hqdn3d=5:4:9:7,scale=270:240:flags=lanczos,format=gray,curves=all='0/0 .10/0 .30/.13 .58/.50 .75/1 1/1',"
        "format=rgb24,colorchannelmixer=rr=1:gg=.94:bb=.82")
def run(*a): subprocess.run([str(x) for x in a], check=True)
def clip(film, out, name, side):
    tube, at, long, x = CLIPS[name]; f = f'{out}/{name}-{tube+side}'
    vf = f'fps={FPS},crop=1215:1080:{x}:0,{LOOK},crop=135:240:{135*side}:0'
    run('ffmpeg', '-y', '-v', 'error', '-ss', at, '-t', long+.5, '-i', film, '-an', '-filter_complex',
        f'{vf},split[a][b];[a]palettegen=max_colors=24:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-frames:v', round(long*FPS), '-loop', 0, f + '.raw.gif')
    run('gifsicle', '-O3', f'--lossy={LOSSY}', f + '.raw.gif', '-o', f + '.gif'); os.remove(f + '.raw.gif')
    if name in ('boat', 'wheel', 'minnie'):            # What the tubes show before their turn: the first frame
        run('ffmpeg', '-y', '-v', 'error', '-i', f + '.gif', '-frames:v', 1, f + '.png')
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as e: [j.result() for j in [e.submit(clip, *sys.argv[1:3], n, s) for n in CLIPS for s in (0, 1)]]
