"""Draws the tiki mug clock face, where each number is itself a mug: a barrel, a moai, a parrot, a skull, a zombie,
a pineapple, a puffer fish, a shark, an octopus and a volcano, each with its own garnish.
Usage: python3 dial_mugs.py OUTDIR   (writes 0-9, colon, space, am and pm as 135x240 BMPs with 128 colours)
Needs Playwright, Pillow and Chrome. The background is black, as the displays show dark colours much brighter."""
import asyncio, io, math, os, random, sys
from PIL import Image
from playwright.async_api import async_playwright
g = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen.py')).read().split('async def main')[0], g)
flower = g['flower']

K, W = '#0a0408', 246                                   # outline colour, and thickness of a number
L, R, T, M, B, C = 262, 818, 610, 1090, 1590, 540
PATH = {
    0: f'M{L} {T}H{R}V{B}H{L}Z', 1: f'M400 790L590 {T}V{B}M350 {B}H800', 2: f'M{L} {T}H{R}V{M-40}L{L} {B-70}V{B}H{R}',
    3: f'M{L} {T}H{R}V{B}H{L}M{R} {M}H{L+130}', 4: f'M{L} {T}V{M+110}H{R+10}M{R-60} {T}V{B}', 5: f'M{R} {T}H{L}V{M}H{R}V{B}H{L}',
    6: f'M{R} {T}H{L}V{B}H{R}V{M}H{L}', 7: f'M{L} {T}H{R}V{T+120}L450 {B}', 8: f'M{L} {T}H{R}V{B}H{L}ZM{L} {M}H{R}', 9: f'M{R} {M}H{L}V{T}H{R}V{B}H{L}'}

def st(p, w, c, e=''): return f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {e}/>'
def shape(p, c, w=12): return f'<path d="{p}" fill="{c}" stroke="{K}" stroke-width="{w}" stroke-linejoin="round"/>'
def circ(x, y, r, c, w=0): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"' + (f' stroke="{K}" stroke-width="{w}"' if w else '') + '/>'
def body(d, main, light, dark, pattern=''):
    """The number in shiny glaze, with the pattern only inside it."""
    p = PATH[d]
    return (f'<mask id="in">{st(p, W, "#fff")}</mask>' + st(p, W + 34, K) + f'<g mask="url(#in)"><rect width="1080" height="1920" fill="{dark}"/>'
            f'<g transform="translate(-13,-15)">{st(p, W - 26, light)}</g>{st(p, W - 52, main)}{pattern}'
            f'<path d="M{L-78} {T+150}V{T-20}Q{L-78} {T-76} {L-10} {T-80}" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" opacity=".7"/></g>')
def drips(c, lengths, y=T-40):
    n = len(lengths); w = 860 / n; s = f'M110 420H970V{y}'
    for i, l in enumerate(reversed(lengths)):
        x = 970 - i * w
        s += f'V{y+l}a{w*.3} {w*.3} 0 0 1 {-w*.6} 0V{y}a{w*.2} {w*.2} 0 0 0 {-w*.4} 0'
    return f'<path d="{s}V420Z" fill="{c}" stroke="{K}" stroke-width="9"/>'
def rim(c, x=C, w=850): return f'<rect x="{x-w/2}" y="{T-W/2-40}" width="{w}" height="76" rx="36" fill="{c}" stroke="{K}" stroke-width="13"/>'
def eye(x, y, r=62, iris=K, px=0, py=6, white='#fffbe6'): return circ(x, y, r + 14, K) + circ(x, y, r, white) + circ(x + px, y + py, r * .55, iris) + circ(x + px, y + py, r * .3, K) + circ(x + px - r*.18, y + py - r*.2, r * .17, '#fff')
def two(f, c=C): return f + f'<g transform="translate({2*c},0) scale(-1,1)">{f}</g>'
def teeth(x, y, w, h=96, n=0, gaps=()):
    n = n or max(2, round(w / 66)); t = (w - 24) / n
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="28" fill="{K}"/>' + ''.join(f'<rect x="{x-w/2+15+i*t}" y="{y-h/2+13}" width="{t-6}" height="{h-26}" rx="10" fill="#fffbe6"/>' for i in range(n) if i not in gaps)
def fangs(x, y, w, h, n, c='#fff'):
    t = w / n
    return shape(f'M{x-w/2-24} {y-h*.6}Q{x} {y-h*.2} {x+w/2+24} {y-h*.6}Q{x+w/2} {y+h*.75} {x} {y+h*.8}Q{x-w/2} {y+h*.75} {x-w/2-24} {y-h*.6}z', '#8f1024') + ''.join(f'<path d="M{x-w/2+i*t} {y-h*.48+18*math.sin(math.pi*(i+.5)/n)}h{t}l{-t/2} {h*.72}z" fill="{c}" stroke="{K}" stroke-width="6"/>' for i in range(n))

def straw(x, c, a, stripe='#fff'):
    return f'<g transform="rotate({a},{x},520)"><rect x="{x-24}" y="130" width="48" height="400" rx="14" fill="{c}" stroke="{K}" stroke-width="10"/>' + ''.join(f'<path d="M{x-19} {y}l38-30v30l-38 30z" fill="{stripe}"/>' for y in range(190, 500, 84)) + '</g>'
def umbrella(x, y, a='#ff4f6d', b='#ffd23f'): return f'<g transform="translate({x},{y}) rotate(-14)"><path d="M0 0V270" stroke="#e8c98a" stroke-width="18"/>{shape("M-185 24Q0-175 185 24Z", a)}<path d="M-64 24Q-34-74 0-80Q34-74 64 24Z" fill="{b}"/></g>'
def slice_(x, y, c, flesh, r=112): return circ(x, y, r, c, 11) + circ(x, y, r * .8, '#fff6d8') + ''.join(f'<path transform="translate({x},{y}) rotate({i*60})" d="M0-10L{-r*.3}-{r*.62}Q0-{r*.82} {r*.3}-{r*.62}z" fill="{flesh}"/>' for i in range(6))
def leaves(x, y, spec): return ''.join(f'<path transform="translate({x},{y}) rotate({a})" d="M-40 0Q-46-{l*.55} 0-{l}Q46-{l*.55} 40 0z" fill="{c}" stroke="{K}" stroke-width="10"/>' for a, l, c in spec)
def cherry(x, y): return f'<path d="M{x} {y}q20-90 80-120" fill="none" stroke="#5cc93a" stroke-width="12"/>' + circ(x, y, 50, '#ff2040', 10) + circ(x - 15, y - 17, 13, '#fff')

def barrel():
    p = ''.join(f'<path d="M{x} 400V1800" stroke="#7a3a0c" stroke-width="12"/>' for x in range(170, 960, 92))
    p += ''.join(f'<rect y="{y}" width="1080" height="74" fill="#ffd23f" stroke="{K}" stroke-width="10"/>' + ''.join(circ(x, y + 37, 13, '#8a5204') for x in range(180, 960, 90)) for y in (800, 1340))
    lid = lambda x: eye(x, T + 14, 66, '#7a3a0c', 0, 16) + f'<path d="M{x-80} {T+10}a80 80 0 0 1 160 0z" fill="#b85f1c" stroke="{K}" stroke-width="11"/>'
    return umbrella(390, 250) + slice_(720, 420, '#ff8a1f', '#ffa53a') + body(0, '#e08a35', '#ffd9a0', '#7a3a0c', p) + rim('#ffd23f') + lid(400) + lid(680) + f'<path d="M370 {B-40}Q540 {B+90} 710 {B-40}" fill="none" stroke="{K}" stroke-width="30" stroke-linecap="round"/>' + circ(690, B - 6, 24, '#ff8a7a')
def moai():
    r = random.Random(3); x = 590
    p = ''.join(circ(r.randint(250, 860), r.randint(560, 1700), r.randint(6, 15), '#6b808b') for _ in range(110)) + f'<path d="M240 1480H900V1560l-60-30-60 30-60-30-60 30-60-30-60 30-60-30-60 30-60-30-60 30z" fill="#5cc93a" stroke="{K}" stroke-width="9"/>'
    face = two(f'<path d="M{x-24} {T+196}h-86v42h70z" fill="{K}"/>' + circ(x - 70, T + 218, 13, '#ffd23f'), x)
    face += shape(f'M{x-128} {T+120}H{x+128}V{T+178}H{x+52}L{x+70} {T+470}Q{x} {T+520} {x-70} {T+470}L{x-52} {T+178}H{x-128}z', '#c3d3db')
    face += f'<path d="M{x-34} {T+474}h20M{x+14} {T+474}h20" stroke="{K}" stroke-width="16" stroke-linecap="round"/>' + shape(f'M{x-96} {T+590}Q{x} {T+540} {x+96} {T+590}Q{x} {T+650} {x-96} {T+590}z', '#c3d3db') + f'<path d="M{x-84} {T+592}H{x+84}" stroke="{K}" stroke-width="13"/>'
    return leaves(x, 500, ((-62, 220, '#157a4e'), (62, 220, '#157a4e'), (-30, 270, '#1d9a60'), (30, 270, '#1d9a60'))) + straw(610, '#ff4f6d', 8) + body(1, '#9db2bd', '#e6f1f6', '#4a5f6a', p) + rim('#5cc93a', x, 330) + face
def parrot():
    p = ''.join(f'<path d="M{x-46} {y}a46 46 0 0 0 92 0" fill="none" stroke="#a01520" stroke-width="13"/>' for k, y in enumerate(range(720, 1300, 62)) for x in range(130 + (k % 2) * 46, 1000, 92))
    p += f'<path d="M100 1330L1000 1230V1420L100 1480z" fill="#ffd23f"/><path d="M100 1450L1000 1370V1800H100z" fill="#2a8cf0"/>' + ''.join(f'<path d="M{x} 1500q60 90 10 240" fill="none" stroke="#0d3f8a" stroke-width="16"/>' for x in range(220, 1000, 96))
    crest = leaves(560, 510, ((-46, 270, '#2a8cf0'), (-18, 330, '#ffd23f'), (12, 330, '#ff8a1f'), (40, 270, '#4fd05a')))
    beak = shape(f'M290 {T-96}Q90 {T-110} 92 {T+70}Q100 {T+200} 190 {T+230}Q190 {T+120} 300 {T+100}z', '#ffc21f', 13) + f'<path d="M116 {T+30}Q200 {T+10} 290 {T+30}" fill="none" stroke="{K}" stroke-width="12"/>'
    face = f'<ellipse cx="455" cy="{T}" rx="128" ry="98" fill="#fffbe6" stroke="{K}" stroke-width="11"/>' + circ(450, T, 54, '#ffc21f', 10) + circ(446, T, 28, K) + circ(436, T - 12, 10, '#fff')
    return straw(790, '#3fd4c0', 14) + crest + body(2, '#f23a36', '#ffa08c', '#8a0f1c', p) + rim('#ff8a1f', 610, 640) + beak + face
def skull():
    p = f'<path d="M90 400H990V{T+4}Q760 {T-40} 540 {T-34}T90 {T-4}z" fill="#e02a3c" stroke="{K}" stroke-width="10"/>' + ''.join(circ(x, y, 17, '#fff') for x, y in ((210, 545), (330, 520), (450, 545), (570, 520), (690, 545), (810, 520), (900, 560)))
    p += f'<path d="M900 860l-70 60 44 54-60 70M250 {M-60}" fill="none" stroke="#8a6a3a" stroke-width="13"/>'
    sock = lambda x: f'<ellipse cx="{x}" cy="{T+44}" rx="92" ry="76" fill="{K}"/>' + circ(x, T + 48, 36, '#ff5a1a') + circ(x, T + 48, 17, '#ffe27a')
    sword = f'<g transform="rotate(24,740,420)"><path d="M740 130L766 180V480H714V180z" fill="#dfe8ee" stroke="{K}" stroke-width="10"/></g>' + cherry(745, 400)
    knot = shape(f'M930 {T-60}q120-70 118 10q-40 60-118 30zM930 {T-30}q110 40 80 120q-70 0-110-70z', '#e02a3c')
    return sword + slice_(370, 430, '#4fb83a', '#a8e86a') + body(3, '#f4e7c6', '#ffffff', '#a07c46', p) + knot + sock(390) + sock(660) + f'<path d="M525 {T+122}l-26-48 26-26 26 26z" fill="{K}"/>' + teeth(500, B + 6, 560, 120, 8, (5,)) + f'<path d="M430 {M}H640M470 {M-34}v68M540 {M-34}v68M610 {M-34}v68" stroke="#8a6a3a" stroke-width="13" stroke-linecap="round"/>'
def zombie():
    p = drips('#a05cf0', (60, 100, 50, 120, 40, 30, 90, 60), T - 60)
    stitch = lambda x, y, a: f'<g transform="translate({x},{y}) rotate({a})" stroke="{K}" stroke-width="13" stroke-linecap="round"><path d="M-90 0H90M-60-26V26M-20-26V26M20-26V26M60-26V26"/></g>'
    big = eye(L, T + 160, 84, '#e02a3c', 8, 4) + f'<path d="M{L-70} {T+130}l34 12M{L-60} {T+200}l30-14M{L+66} {T+120}l-24 18" stroke="#e02a3c" stroke-width="8"/>'
    x = R - 60
    small = eye(x, T + 170, 60, '#1f5c10', -8, 14) + f'<path d="M{x-76} {T+176}a76 76 0 0 1 152-20z" fill="#4a9a30" stroke="{K}" stroke-width="11"/>'
    mint = leaves(x, 480, ((-60, 170, '#1d9a60'), (60, 170, '#1d9a60'), (0, 230, '#3fd488')))
    return straw(250, '#ff4f6d', -6) + mint + cherry(x + 95, 440) + body(4, '#7ad84e', '#d4ffa8', '#2a6a18', p) + rim('#c79aff', L, 300) + rim('#c79aff', x, 300) + big + small + teeth(490, M + 116, 330, 112, 5, (1,)) + stitch(x, B - 70, -10) + stitch(L + 4, T + 330, 8)
def pineapple():
    p = ''.join(f'<path d="M{x} 400l1400 1400M{x+1400} 400l-1400 1400" stroke="#b86a08" stroke-width="13"/>' for x in range(-1300, 1100, 124)) + ''.join(circ(80 + i * 124 + (j % 2) * 62, 442 + j * 62, 11, '#fff0a0') for i in range(8) for j in range(20))
    crown = leaves(C, 520, ((-74, 250, '#157a4e'), (74, 250, '#157a4e'), (-48, 310, '#1d9a60'), (48, 310, '#1d9a60'), (-20, 370, '#3fd488'), (20, 370, '#3fd488')))
    shades = shape(f'M190 {T-70}H890L874 {T-10}Q850 {T+104} 720 {T+104}Q600 {T+104} 580 {T-14}H500Q480 {T+104} 360 {T+104}Q230 {T+104} 206 {T-10}z', '#15101c', 14) + f'<path d="M260 {T-20}l70-24-60 96zM650 {T-20}l70-24-60 96z" fill="#5ad0ff"/>'
    grin = f'<path d="M290 {B-46}Q500 {B+20} 740 {B-46}Q700 {B+88} 510 {B+88}Q330 {B+88} 290 {B-46}z" fill="{K}"/><path d="M326 {B-14}Q500 {B+36} 706 {B-14}L690 {B+16}Q510 {B+62} 344 {B+16}z" fill="#fffbe6"/><rect x="560" y="{B+4}" width="52" height="40" fill="#ffb020"/>'
    return straw(800, '#ff4f6d', 20) + crown + body(5, '#ffbe1a', '#fff3a8', '#a85c00', p) + shades + grin
def puffer():
    r = random.Random(8); s = ''
    for x, y, a in [(x, T - 128, 0) for x in (190, 310, 540, 800, 900)] + [(134, y, -90) for y in range(580, 1700, 118)] + [(946, y, 90) for y in [T, *range(1070, 1660, 118)]] + [(128, 480, -45), (950, 480, 45), (134, 1716, -135), (946, 1716, 135)]:
        s += f'<path transform="translate({x},{y}) rotate({a})" d="M-46 24L0-104L46 24z" fill="#ffe27a" stroke="{K}" stroke-width="10"/>'
    p = ''.join(circ(r.randint(150, 940), r.randint(500, 1500), r.randint(13, 27), '#0a7a80') for _ in range(56)) + f'<path d="M100 1500Q540 1400 1000 1500V1800H100z" fill="#fff3c0"/>'
    lips = f'<ellipse cx="560" cy="{M+10}" rx="112" ry="84" fill="#ff7a9a" stroke="{K}" stroke-width="13"/><ellipse cx="560" cy="{M+10}" rx="50" ry="36" fill="{K}"/>'
    fin = shape(f'M420 {B-20}q-110-70-150 20q40 90 150 40z', '#ffb020')
    return straw(690, '#ffd23f', 12, '#ff4f6d') + slice_(400, 390, '#ffd23f', '#ffe97a') + s + body(6, '#22c8c0', '#b8fff4', '#0a5f6a', p) + eye(370, T - 6, 92, '#ff8a1f', 14, 0) + eye(690, T - 6, 92, '#ff8a1f', -14, 0) + lips + fin
def shark():
    p = '<path d="M560 1000L700 1060 520 1700H300z" fill="#e8f6ff" opacity=".9"/>'
    fin = shape(f'M720 1010Q900 930 1010 1010Q900 1060 880 1190L650 1200z', '#2a86d0', 14)
    top = shape(f'M610 500Q660 260 850 190Q800 330 860 500z', '#3a9cec', 14)
    gills = ''.join(f'<path d="M{700-i*30} {880+i*62}l96 44" stroke="{K}" stroke-width="16" stroke-linecap="round"/>' for i in range(3))
    brow = two(f'<path d="M270 {T-92}L450 {T-42}" stroke="{K}" stroke-width="26" stroke-linecap="round"/>')
    return straw(330, '#ff4f6d', -12) + flower(470, 440, .8, '#ffd23f') + top + fin + body(7, '#3a9cec', '#bfe4ff', '#124a86', p) + eye(365, T - 40, 50, K, 8, 4) + eye(715, T - 40, 50, K, -8, 4) + brow + fangs(C, T + 74, 470, 104, 7) + gills
def octopus():
    def arm(y, d):
        p = f'M{C+d*330} {y}q{d*150} 40 {d*158}-70q{-d*6}-76 {-d*66}-62q{-d*34} 18 {-d*6} 48'
        return st(p, 84, K) + st(p, 58, '#f058c8') + st(p, 14, '#ffd0f0', 'stroke-dasharray="1 40"')
    cup = lambda x, y: circ(x, y, 27, '#ffd0f0') + circ(x, y, 13, '#b02a90')
    cups = ''.join(cup(x, y) for x, y in [(x, B + 62) for x in range(230, 900, 88)] + [(L - 62, y) for y in range(1180, 1540, 88)] + [(R + 62, y) for y in range(1180, 1540, 88)])
    smile = f'<path d="M430 {M-20}Q540 {M+90} 650 {M-20}z" fill="{K}"/><path d="M490 {M+22}Q540 {M+50} 590 {M+22}Q540 {M}  490 {M+22}z" fill="#ff5a7a"/>'
    brow = f'<path d="M300 {T-60}Q370 {T-120} 450 {T-76}M640 {T-96}Q720 {T-120} 790 {T-50}" fill="none" stroke="{K}" stroke-width="22" stroke-linecap="round"/>'
    return umbrella(720, 260, '#3fd4c0', '#fff') + flower(380, 420, .85, '#ffd23f') + ''.join(arm(y, d) for y in (1230, 1440, 1650) for d in (-1, 1)) + body(8, '#f058c8', '#ffd0f4', '#8a1470', drips('#7a3cf0', (40, 90, 50, 30, 50, 80, 40), T - 80) + cups) + rim('#c79aff') + eye(385, T + 30, 76, '#7a3cf0', 10) + eye(695, T + 30, 76, '#7a3cf0', -10) + two(circ(400, M + 24, 26, '#ff9ae0')) + smile
def volcano():
    p = ''.join(shape(q, '#7a1c10', 0) for q in ('M880 800l120-60v260l-90-40zM130 860l110 30-20 130-100 20zM880 1240l110 40v200l-130-60zM300 1500l120 30-40 200H240z', 'M620 1560l110-40 60 180H600zM520 1000l110 40-20 100-100 10z'))
    p += f'<path d="M830 640l-40 170 60 120-50 150 50 160-60 130M180 720l80 110-60 90M860 1500l-150 40-110-30-130 60-150-30M700 {M}l-120 24-90-30-120 30" fill="none" stroke="#ffd23f" stroke-width="22" stroke-linejoin="round"/>' + drips('#ffc21f', (130, 40, 30, 60, 30, 40, 210), T - 70)
    fire = shape('M300 520Q200 330 350 230Q360 320 420 330Q400 160 560 60Q550 210 650 280Q700 260 700 180Q850 320 780 520z', '#ff5a1a', 13) + '<path d="M390 520Q340 410 420 370Q460 420 490 400Q480 280 570 210Q580 330 650 390Q690 440 670 520z" fill="#ffc21f"/><path d="M470 520Q450 450 540 380Q610 450 600 520z" fill="#fff6c0"/>'
    mad = lambda: two(f'<path d="M290 {T-46}L480 {T+6}Q470 {T+92} 390 {T+88}Q300 {T+76} 290 {T-46}z" fill="#ffe94a" stroke="{K}" stroke-width="14"/>' + circ(410, T + 34, 24, K))
    jaw = f'<path d="M280 {B-50}l80 34 60-40 80 40 80-40 60 40 90-34-30 120-70-26-60 34-70-34-70 34-60-34-60 26z" fill="{K}"/><path d="M320 {B}l60 16 50-20 70 22 70-22 60 20 66-14-14 36-60-14-60 22-62-22-62 22-60-22-44 14z" fill="#ffe94a"/>'
    return fire + body(9, '#f2541c', '#ffb888', '#7a1c10', p) + rim('#8a2a18') + mad() + jaw

# AM is the morning after: a tiki hut with the sun coming up behind it, over a sleepy mug of coffee.
# PM is ready for the party: a flaming torch, over a night owl.
HUT, TORCH, EM = 'M250 850L540 330L830 850M390 700H690', 'M330 850V400H700Q780 400 780 480V560Q780 640 700 640H330', 'M262 1650V1130L540 1400L818 1130V1650'
def letter(name, p, main, light, dark, pattern='', w=168):
    return (f'<mask id="{name}">{st(p, w, "#fff")}</mask>' + st(p, w + 34, K) + f'<g mask="url(#{name})"><rect width="1080" height="1920" fill="{dark}"/>'
            f'<g transform="translate(-10,-12)">{st(p, w - 20, light)}</g>{st(p, w - 38, main)}{pattern}</g>')
def steam(x, y): return st(f'M{x} {y}q-34-34 0-68t0-68', 34, K) + st(f'M{x} {y}q-34-34 0-68t0-68', 18, '#fff')
def am():
    sun = ''.join(f'<path transform="translate(540,350) rotate({a})" d="M-34-200L0-318L34-200z" fill="{"#ffd23f" if k % 2 else "#ff8a1f"}"/>' for k, a in enumerate(range(-100, 101, 25))) + circ(540, 350, 196, '#ffd23f')
    straws = ''.join(f'<path d="M{x} {y}l{(x-540)*.1} 74" stroke="#8a5204" stroke-width="13" stroke-linecap="round"/>' for k, y in enumerate(range(270, 640, 76)) for x in range(170 + k % 2 * 22, 930, 44))
    hut = letter('hut', HUT, '#ffb52b', '#ffe9a0', '#8a5204', straws)
    # Its door posts are carved, and the beam across it is a row of teeth
    hut += eye(338, 742, 44, '#7a3a0c') + eye(742, 742, 44, '#7a3a0c') + teeth(540, 716, 260, 86, 5)
    crema = f'<path d="M100 1000H980V1160q-50 60-100 0t-100 0-100 60-100 0-100 60-100 0-100 0-100 60-100 0-100 0z" fill="#fff3dc" stroke="{K}" stroke-width="9"/>'
    lid = lambda x: eye(x, 1296, 62, '#7a3a0c', 0, 26) + f'<path d="M{x-76} {1312}a76 76 0 0 1 152 0z" fill="#ff7a4a" stroke="{K}" stroke-width="11"/><path d="M{x-46} 1392q46 30 92 0" fill="none" stroke="#8a1f0a" stroke-width="13" stroke-linecap="round"/>'
    yawn = f'<ellipse cx="540" cy="1440" rx="62" ry="50" fill="{K}"/><ellipse cx="540" cy="1462" rx="34" ry="20" fill="#ff7a8a"/>'
    return sun + hut + letter('em', EM, '#f2541c', '#ffb888', '#7a1c10', crema) + steam(490, 1200) + steam(590, 1200) + lid(262) + lid(818) + yawn
def pm():
    star = lambda x, y, k, c='#fff': f'<path transform="translate({x},{y}) scale({k})" d="M0-40L10-10L40 0L10 10L0 40L-10 10L-40 0L-10-10z" fill="{c}"/>'
    moon = '<path transform="translate(800,190) scale(.95)" d="M40-128A130 130 0 1 0 118 70A104 104 0 0 1 40-128z" fill="#ffe9a0"/>' + star(610, 130, .9) + star(960, 350, .8)
    fire = shape('M240 350Q170 210 280 130Q290 190 330 190Q310 90 400 30Q400 120 450 180Q500 260 425 350z', '#ff5a1a', 12) + '<path d="M290 350Q260 270 320 220Q350 240 360 180Q420 260 385 350z" fill="#ffd23f"/>'
    p = ''.join(star(x, y, k, '#ffe9a0') for x, y, k in ((480, 400, .8), (620, 408, 1), (776, 470, .9), (720, 610, .8), (560, 640, 1)))
    p += ''.join(f'<rect x="200" y="{y}" width="230" height="24" fill="#16288a"/>' for y in (510, 740))
    torch = letter('torch', TORCH, '#4a7cff', '#c4d8ff', '#1c2f9a', p) + f'<rect x="226" y="306" width="208" height="64" rx="28" fill="#ffd23f" stroke="{K}" stroke-width="12"/>'
    feathers = ''.join(f'<path d="M{x-34} {y}a34 34 0 0 0 68 0" fill="none" stroke="#5a1fa8" stroke-width="12"/>' for k, y in enumerate(range(1430, 1740, 48)) for x in range(150 + k % 2 * 34, 960, 68))
    tufts = two(shape('M182 1130L130 960L340 1066z', '#b06aff', 13))
    stare = lambda x, d: circ(x, 1240, 128, K) + circ(x, 1240, 114, '#ffd23f') + circ(x, 1240, 78, '#fffbe6') + circ(x + d, 1240, 46, K) + circ(x + d - 16, 1222, 15, '#fff')
    beak = shape('M476 1350H604L540 1490z', '#ff9a1f', 13)
    feet = ''.join(f'<path d="M{x-56} 1752v-34M{x} 1760v-40M{x+56} 1752v-34" stroke="#ff9a1f" stroke-width="28" stroke-linecap="round"/>' for x in (262, 818))
    return moon + fire + torch + tufts + letter('em', EM, '#a05cf0', '#e2c4ff', '#4a1a90', feathers) + stare(290, 14) + stare(790, -14) + beak + feet
def coconut(y): return circ(C, y, 168, '#8a4a1c', 10) + circ(C, y, 136, '#fffbee') + circ(C, y, 92, '#dff6f0') + f'<path d="M{C-60} {y-20}a66 66 0 0 1 50-46" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'
LEI = ''.join(flower(x, y, .5, c) for x, y, c in ((300, 1715, '#ffd23f'), (420, 1690, '#ff8a1f'), (660, 1690, '#ff8a1f'), (780, 1715, '#ffd23f'), (540, 1680, '#ff3f74')))
MUGS = [barrel, moai, parrot, skull, zombie, pineapple, puffer, shark, octopus, volcano]
ART = {**{str(i): f for i, f in enumerate(MUGS)}, 'space': lambda: LEI, 'colon': lambda: f'<g transform="translate(80,250)">{straw(C, "#ff4f6d", 12)}</g>' + coconut(850) + flower(430, 730, .55) + coconut(1300) + flower(655, 1190, .55, '#ffd23f'),
       'am': am, 'pm': pm}

def page(name):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><rect width="1080" height="1920" fill="#000"/>'
            '<rect y="1800" width="1080" height="120" fill="#6a3510"/><rect y="1788" width="1080" height="24" fill="#c07a30"/>' + ART[name]() + '</svg>')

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
