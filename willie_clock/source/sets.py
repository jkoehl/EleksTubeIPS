"""Makes the Steamboat Willie clock face and slides from the 1928 film, and matching weather icons.
Usage: python3 sets.py FILM OUTDIR, then pack each folder with tools/pack_images.py. Needs ffmpeg, Playwright, Pillow and Chrome."""
import asyncio, os, subprocess, sys
from art import *
from scene import LOOK
from PIL import ImageDraw, ImageOps
CREAM = (255, 240, 209)
# The picture over each number: seconds into the film, then its middle and half its width in the film's pixels
IRIS = {'0': (16.6, 650, 600, 480), '1': (28.4, 850, 440, 340), '2': (179.3, 600, 420, 330), '3': (40.4, 840, 540, 450), '4': (62.5, 660, 300, 290),
        '5': (81, 720, 400, 340), '6': (130.4, 810, 400, 300), '7': (39.2, 860, 420, 370), '8': (215, 760, 370, 340), '9': (280, 560, 420, 330),
        'am': (26.2, 850, 440, 340), 'pm': (451.2, 700, 660, 280)}
SLIDES = {0: (20, 40), 1: (39.2, 40), 2: (257.5, 40)}    # Each is two tubes wide
T, M, B, A, Z = 116, 163, 210, 40, 95
NUM = {'0': f'M{A} {T+18}Q{A} {T} 67 {T}T{Z} {T+18}V{B-18}Q{Z} {B} 67 {B}T{A} {B-18}z', '1': f'M50 {T+12}L70 {T}V{B}M48 {B}H92', '2': f'M{A} {T+16}Q{A+4} {T} 67 {T}T{Z} {T+22}Q{Z} {M} {A} {B}H{Z+2}',
       '3': f'M{A} {T}H{Z}L64 {M-6}Q{Z} {M-8} {Z} {M+20}T64 {B}Q46 {B} {A-2} {B-13}', '4': f'M80 {B}V{T}L{A-6} {M+18}H{Z+5}', '5': f'M{Z-3} {T}H{A+4}V{M-8}Q{Z} {M-18} {Z} {M+17}T66 {B}Q48 {B} {A-2} {B-11}',
       '6': f'M{Z-8} {T}Q{A} {T+18} {A} {M+18}Q{A} {B} 67 {B}T{Z} {M+20}T67 {M-6}T{A+2} {M+16}', '7': f'M{A-2} {T}H{Z}Q66 {M} 60 {B}', '8': f'M67 {T}Q{Z-2} {T} {Z-2} {T+22}T67 {M-3}T{A+2} {T+22}T67 {T}M67 {M-3}Q{Z+2} {M-3} {Z+2} {M+22}T67 {B}T{A-2} {M+22}T67 {M-3}',
       '9': f'M{Z-2} {M-12}Q{Z-6} {M+8} 67 {M+8}T{A} {T+24}T67 {T}T{Z} {T+28}Q{Z} {M+30} {A+8} {B}', 'am': 'M22 200V152Q22 132 38 132T54 152V200M22 174H54M80 200V132L97 162L114 132V200', 'pm': 'M22 200V132H38Q56 132 56 150T38 168H22M80 200V132L97 162L114 132V200'}
def number(n):                                         # Fat cream lettering with a shine, like a title card's
    if n == 'colon': return ''.join(C(67, y, 13, '#fff0d1')+C(63, y-4, 3, '#fff') for y in (140, 188))
    w = 17 if len(n) > 1 else 25
    return G(L(NUM[n], '#6d6250', w), 3, 4)+L(NUM[n], K, w+3)+L(NUM[n], '#fff0d1', w-1)+G(L(NUM[n], '#a39679', 2), 4, 4.5)
def frame(film, at, crop, size):                       # A still from the film, in the scene's tones
    look = LOOK.replace('270:240', '%d:%d' % size)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(at), '-i', film, '-frames:v', '1', '-vf', f'crop={crop},{look}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    return Image.frombytes('RGB', size, raw)
async def main(film, out):
    for d in ('face', 'weather', 'slides'): os.makedirs(f'{out}/{d}', exist_ok=True)
    black = '<rect width="135" height="240" fill="#000"/>'
    ims = await shoot([(n, tube(1, black+number(n))) for n in [*NUM, 'colon']]+[('w'+n, tube(1, black+icon(n))) for n in ICONS])
    ims['space'] = Image.new('RGB', (135, 240))
    for n, im in ims.items():
        if n[0] == 'w': im = ImageOps.colorize(ImageOps.autocontrast(im.crop((0, 0, 116, 116)).convert('L')), 'black', CREAM); save_bmp(im, f'{out}/weather/{n[1:]}.bmp', 16); continue
        if n in IRIS:                                  # The film shows through a circle, as when it irises in
            at, x, y, r = IRIS[n]; r = int(min(r, x, y, 1296-x, 1080-y)); s = 96
            m = Image.new('L', (s*4, s*4)); ImageDraw.Draw(m).ellipse((8, 8, s*4-8, s*4-8), fill=255); m = m.resize((s, s), Image.LANCZOS)
            ring = Image.new('L', (s*4, s*4)); ImageDraw.Draw(ring).ellipse((3, 3, s*4-4, s*4-4), outline=255, width=9)
            im.paste(frame(film, at, f'{2*r}:{2*r}:{x-r}:{y-r}', (s, s)), (20, 3), m); im.paste(CREAM, (20, 3, 20+s, 3+s), ring.resize((s, s), Image.LANCZOS))
        save_bmp(im, f'{out}/face/{n}.bmp', 64)
    for i, (at, x) in SLIDES.items():
        f = frame(film, at, f'1215:1080:{x}:0', (270, 240))
        for k in (0, 1): save_bmp(f.crop((k*135, 0, k*135+135, 240)), f'{out}/slides/{i*2+k}.bmp', 64)
if __name__ == '__main__': asyncio.run(main(*sys.argv[1:3]))
