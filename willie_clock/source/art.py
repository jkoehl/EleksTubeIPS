"""Drawing helpers and weather icons. Units are the display's own pixels, 135x240 to a tube."""
import asyncio, io, math, os, random, struct
from PIL import Image
K = '#07050c'; INK = f'stroke="{K}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"'
AMBER, CORAL, TEAL, CREAM, PLUM, CYAN, GOLD = '#ffae2b', '#ff6a45', '#18b8a6', '#ffeccb', '#8a3fd0', '#5ff0ff', '#ffd65a'
TAU = 2*math.pi
sin = lambda p: math.sin(TAU*p)
def sm(a, b, x): x = max(0, min(1, (x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a, b, u): return a+(b-a)*u
def P(d, f='none', e=INK): return f'<path d="{d}" fill="{f}" {e}/>'
def L(d, c, w, e=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {e}/>'
def C(x, y, r, f, e=''): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {e}/>'
def E(x, y, a, b, f, e=''): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{f}" {e}/>'
def G(s, x=0, y=0, r=0, k=1, ky=None, e=''): return f'<g transform="translate({x:.2f},{y:.2f}) rotate({r:.2f}) scale({k:.3f},{(k if ky is None else ky):.3f})" {e}>{s}</g>'
def eye(x, y, r, dx=0, dy=0, shut=0, col='#24104a'):
    if shut: return C(x, y, r, '#d9502f', INK)+L(f'M{x-r*.7} {y+1}q{r*.7} {r*.6} {r*1.4} 0', K, 2.4)
    return C(x, y, r, '#fff', INK)+C(x+dx, y+dy, r*.55, col)+C(x+dx-r*.2, y+dy-r*.22, r*.2, '#fff')
def spark(x, y, r, c='#fff', o=1): return f'<path d="M{x:.1f} {y-r:.1f}Q{x:.1f} {y:.1f} {x+r:.1f} {y:.1f}Q{x:.1f} {y:.1f} {x:.1f} {y+r:.1f}Q{x:.1f} {y:.1f} {x-r:.1f} {y:.1f}Q{x:.1f} {y:.1f} {x:.1f} {y-r:.1f}z" fill="{c}" opacity="{o:.2f}"/>'

def tube(n, s): return f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="{(n-1)*135} 0 135 240">{s}</svg>'

async def shoot(jobs, pages=6):                        # jobs: (path, svg). Returns {path: image}, 135x240
    from playwright.async_api import async_playwright
    done, todo = {}, list(jobs)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome')
        async def work():
            t = await b.new_page(viewport=dict(width=540, height=960))
            while todo:
                path, s = todo.pop()
                await t.set_content('<style>*{margin:0}svg{display:block}</style>'+s)
                done[path] = Image.open(io.BytesIO(await t.screenshot())).convert('RGB').resize((135, 240), Image.LANCZOS)
        await asyncio.gather(*(work() for _ in range(pages))); await b.close()
    return done
def save_bmp(im, path, colors=128):
    q = im.quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    if colors > 16: return q.save(path)
    w, h = q.size; row = (w*4+31)//32*4; pal = (q.getpalette() or [])[:48]; pal += [0]*(48-len(pal)); px = q.load(); d = b''
    for y in range(h-1, -1, -1):                       # Pillow only writes 8 bits a pixel
        r = [px[x, y] for x in range(w)]+[0]*(row*2-w); d += bytes(r[i] << 4 | r[i+1] for i in range(0, row*2, 2))
    c = b''.join(bytes((pal[i+2], pal[i+1], pal[i], 0)) for i in range(0, 48, 3))
    open(path, 'wb').write(b'BM'+struct.pack('<IHHI', 118+len(d), 0, 0, 118)+struct.pack('<IiiHHIIiiII', 40, w, h, 1, 4, 0, len(d), 3780, 3780, 16, 16)+c+d)

# Weather icons, 116x116
def cl(x, y, k=1, c='#eaf4ff', s='#9db4d8'): return G(P('M-34 14Q-46 12-42-2Q-38-14-25-11Q-20-30 0-28Q18-27 22-12Q40-14 42 2Q42 15 30 14z', s)+f'<path d="M-32 7Q-41 5-38-3Q-35-10-23-7Q-18-25 0-24Q15-23 19-8Q36-10 38 1Q38 8 28 7z" fill="{c}"/>', x, y, 0, k)
def orb(x, y, k, night):
    if night: return G(C(0, 0, 25, '#ffe0a0', INK)+C(-8, -7, 5, '#e8b768')+C(8, 7, 7, '#e8b768')+C(29, 20, 9, '#8fe8dc', INK), x, y, 0, k)
    return G(''.join(G(P('M-7-26L0-44L7-26z', AMBER if i % 2 else CORAL), 0, 0, i*36) for i in range(10))+C(0, 0, 26, GOLD, INK)+eye(-9, -3, 6, 1, 0)+eye(9, -3, 6, 1, 0)+L('M-7 10Q0 16 7 10', K, 2.6), x, y, 0, k)
def drops(c=CYAN, n=4): return ''.join(P(f'M{x} {y}q-7 12 0 14q7-2 0-14z', c) for x, y in [(30, 82), (50, 92), (70, 82), (90, 92)][:n])
def icon(n):
    code, night = n[:2], n.endswith('n'); o = orb
    tiny = ''.join(spark(x, y, 5, '#fff') for x, y in ((14, 20), (100, 14), (104, 92))) if night else ''
    if n == 'unknown': return L('M42 44Q42 24 58 24T76 42Q76 54 58 62V74', '#fff', 11)+C(58, 94, 7, '#fff')
    if code == '01': return tiny+o(56, 58, 1.2, night)
    if code == '02': return tiny+o(44, 45, .95, night)+cl(68, 82)
    if code == '03': return tiny+cl(58, 64, 1.2)
    if code == '04': return tiny+cl(44, 48, .95, '#9db4d8', '#5a6a98')+cl(66, 76, 1.05)
    if code == '09': return cl(58, 50, 1.15, '#9db4d8', '#5a6a98')+drops()
    if code == '10': return tiny+o(38, 36, .75, night)+cl(66, 60)+drops()
    if code == '11': return cl(58, 46, 1.2, '#8a6ac8', '#4a2a80')+P('M62 58L40 88H56L48 112L82 78H64L74 58z', GOLD)
    if code == '13': return cl(58, 46, 1.15)+''.join(L('M'+'M'.join(f'{x-7*math.cos(a):.1f} {y-7*math.sin(a):.1f}L{x+7*math.cos(a):.1f} {y+7*math.sin(a):.1f}' for a in (0, TAU/6, TAU/3)), CYAN, 3) for x, y in ((32, 84), (58, 97), (84, 84)))
    return tiny+o(58, 40, .85, night)+''.join(L(f'M{x} {y}q11-8 22 0t22 0t22 0', K, 12)+L(f'M{x} {y}q11-8 22 0t22 0t22 0', c, 7) for x, y, c in ((16, 66, '#eaf4ff'), (34, 82, '#9db4d8'), (18, 98, '#eaf4ff')))
ICONS = [f'{c}{t}' for c in ('01', '02', '03', '04', '09', '10', '11', '13', '50') for t in 'dn']+['unknown']
