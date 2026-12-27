"""Draws the bold bamboo clock face: thick digits on a nearly black sky, to be read from across the room.
The clock's displays show dark blue as bright blue, so what's behind the digits has to be almost black.
Usage: python3 dial_bamboo.py OUTDIR   (writes 0-9, colon, space, am and pm as 135x240 BMPs with 128 colours)
Needs Playwright, Pillow and Chrome. The thatch, lights, flowers and bamboo colours come from gen.py."""
import asyncio, io, math, os, sys
from PIL import Image
from playwright.async_api import async_playwright
g = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split('async def main')[0], g)

W = 176                                  # thickness of a pole; gen.py's are 128
L, R, T, M, B, C = 235, 845, 500, 985, 1470, 540
DIGITS = {
    0: [(L,T,L,B), (R,T,R,B), (L,T,R,T), (L,B,R,B)],
    1: [(330,650,C+20,T), (C+20,T,C+20,B), (300,B,820,B)],
    2: [(R,T,R,M-60), (R,M-60,L,B), (L,T,R,T), (L,B,R,B)],
    3: [(R,T,R,B), (L,T,R,T), (L+130,M,R,M), (L,B,R,B)],
    4: [(L,T,L,M+90), (R-90,T,R-90,B), (L,M+90,R+20,M+90)],
    5: [(L,T,L,M), (R,M,R,B), (L,T,R,T), (L,M,R,M), (L,B,R,B)],
    6: [(L,T,L,B), (R,M,R,B), (L,T,R,T), (L,M,R,M), (L,B,R,B)],
    7: [(R,T,430,B), (L,T,R,T)],
    8: [(L,T,L,B), (R,T,R,B), (L,T,R,T), (L,M,R,M), (L,B,R,B)],
    9: [(L,T,L,M), (R,T,R,B), (L,T,R,T), (L,M,R,M), (L,B,R,B)]}
# Letters are drawn one above the other: side by side, the M's leg under the P's bowl made it look like an A
LETTERS = {
    'A': [(0,0,0,430), (430,0,430,430), (0,0,430,0), (0,235,430,235)],
    'P': [(0,0,0,430), (430,0,430,235), (0,0,430,0), (0,235,430,235)],
    'M': [(0,0,0,430), (500,0,500,430), (0,0,250,260), (500,0,250,260)]}

def lines(seg, colour, width, extra=''):
    return (f'<g stroke="{colour}" stroke-width="{width}" stroke-linecap="round" {extra}>'
            + ''.join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>' for a, b, c, d in seg) + '</g>')

def bamboo(seg, w=W):
    """Poles as one bright shape with one dark edge, so the digit is seen before its joints."""
    s = lines(seg, '#05060f', w + 74) + lines(seg, '#6b3208', w + 10)
    for colour, part in (('#b86a10', .94), ('#e0921c', .78), ('#f7b02c', .56), ('#ffcf62', .28)):
        s += lines(seg, colour, w * part)
    for x1, y1, x2, y2 in seg:
        n = math.hypot(x2 - x1, y2 - y1); a = math.degrees(math.atan2(y2 - y1, x2 - x1)); k = max(2, round(n / 230))
        for i in range(1, k):
            s += (f'<rect transform="translate({x1},{y1}) rotate({a})" x="{n*i/k-13}" y="{-w/2-8}" width="26" height="{w+16}" rx="13" fill="#a85c10" stroke="#4a2005" stroke-width="8"/>')
    return s

def letters(first):
    s = ''
    for c, y in ((first, 455), ('M', 1080)):
        width = max(p[2] for p in LETTERS[c])
        s += bamboo([(a + C - width/2, b + y, c2 + C - width/2, d + y) for a, b, c2, d in LETTERS[c]], 128)
    return s

SUN = ''.join(f'<path transform="translate(150,1640) rotate({i*45})" d="M-22-88L0-134L22-88z" fill="#ffd23f"/>' for i in range(8)) + '<circle cx="150" cy="1640" r="76" fill="#ffb52b"/>'
MOON = '<path transform="translate(140,1640) scale(.8)" d="M40-128A130 130 0 1 0 118 70A104 104 0 0 1 40-128z" fill="#cfe0ff"/>'
ART = {**{str(d): bamboo(s) for d, s in DIGITS.items()}, 'space': '',
       'colon': ''.join(f'<g transform="translate({C},{y})"><circle r="150" fill="#05060f"/><circle r="118" fill="#6b3208"/><circle r="108" fill="#f7b02c"/><circle r="72" fill="#ffcf62"/></g>' for y in (790, 1190)),
       'am': letters('A') + SUN, 'pm': letters('P') + MOON}

def page(name):
    # What stands on the bar: small, and below the digit rather than touching it
    drink = g['mot'][int(name) % 5] if name.isdigit() else ''
    foot = f'<g transform="translate(540,1840) scale(.58) translate(-540,-1840)">{drink}</g>' if drink else ''
    if name in ('space', 'colon'):
        foot = g['flower'](540, 1745, .62)
    leaves = ''.join(g['leaf'](x, y, a, 1, '#03140f') for x, y, a in ((-60, 1500, -62), (1140, 1500, 242), (-60, 1640, -28), (1140, 1640, 208)))
    s = g['svg'](0)
    defs = s[:s.index('</defs>') + 7]
    return (defs + '<defs><linearGradient id="night" x2="0" y2="1"><stop stop-color="#000000"/><stop offset="1" stop-color="#050208"/></linearGradient></defs>'
            '<rect width="1080" height="1920" fill="url(#night)"/>' + leaves
            + '<rect y="1800" width="1080" height="120" fill="url(#wood)"/><rect y="1788" width="1080" height="24" fill="#a8682c"/>'
            + f'<g transform="translate(0,-60)">{g["thatch"]()}<rect width="1080" height="330" opacity=".35"/>{g["lights"]()}</g>' + foot + ART[name] + '</svg>')

async def main(out):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome'); t = await b.new_page(viewport=dict(width=1080, height=1920))
        for n in ART:
            await t.set_content('<style>*{margin:0}svg{display:block}</style>' + page(n))
            Image.open(io.BytesIO(await t.screenshot())).convert('RGB').resize((135, 240), Image.LANCZOS).quantize(
                128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(os.path.join(out, n + '.bmp'))
        await b.close()

if __name__ == '__main__':
    asyncio.run(main(sys.argv[1]))
