"""Draws the "beach to volcano" scene for scene-previewer. Run from this folder:
    python3 scene_beach.py OUTDIR [--half] [piece ...]      frames go to OUTDIR/piece/000.png
--half draws every other frame, for 6.25 a second, which is what the clock has room for.
Needs Playwright and Pillow, and uses the installed Google Chrome."""
import sys, os, io
exec(open('pbase.py').read())
from purple import purple
from PIL import Image
STEP = 5
FPS = 12.5
def sm(a, b, x): x = max(0, min(1, (x-a)/(b-a))); return x*x*(3-2*x)
def mix(a, b, q): return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-q)+int(b[i:i+2],16)*q):02x}' for i in (1, 3, 5))
def sky(d): return SKY.replace('#ffd84a', mix('#ffd84a', '#ff4a2a', d))    # The sun reddens as it gets dark
def steps(d, n=5): return round(d*n)/n        # Darken in a few steps, as each one redraws the whole screen
SEA = '#0fb0b8'
DEEP = f'<rect y="1700" width="1080" height="220" fill="{SEA}"/>'
def low(t, k0=1): return ''.join(f'<path d="M{-240+(k%2)*60+120*((k0*t)%1):.1f} {y}'+'q30-24 60 0t60 0'*13+'" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="12"/>' for k, y in enumerate((1745, 1810, 1870)))
def sand(t, y=1640):
    f = 10*S(t)
    e = f'M-20 {y+f:.0f}Q270 {y-55+f:.0f} 540 {y+f:.0f}T1100 {y-15+f:.0f}'
    r = random.Random(3)
    dots = ''.join(f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(y+70,1900)}" r="{r.randint(5,10)}" fill="#c98a45" opacity=".6"/>' for _ in range(34))
    return f'<path d="{e}V1920H-20z" fill="#ffdc96"/>{dots}<path d="{e}" fill="none" stroke="#fff" stroke-width="34" stroke-linecap="round"/><path d="{e}" transform="translate(0,30)" fill="none" stroke="#e0a860" stroke-width="12" opacity=".7"/>'
def dark(d, k=.62): return f'<rect width="1080" height="1920" fill="#1a0636" opacity="{k*d:.3f}"/>' if d else ''
def glow(d, x=1250, y=1000, r=1100, o=.55): return f'<radialGradient id="gl{x}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}"><stop stop-color="#ff6a1a" stop-opacity="{o*d:.2f}"/><stop offset="1" stop-color="#ff3a1a" stop-opacity="0"/></radialGradient><rect width="1080" height="1920" fill="url(#gl{x})"/>' if d else ''
def ball(x, y, r, a):
    seg = ''.join(f'<path transform="rotate({k*60})" d="M0 0L0 -100A100 100 0 0 1 86.6 -50z" fill="{c}"/>' for k, c in enumerate(['#ff3f74', '#fff6e2', '#ffd23f', '#fff6e2', '#17a38b', '#fff6e2']))
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.0f}) scale({r/100})">{seg}<circle r="100" fill="none" stroke="#160a08" stroke-width="16"/><circle r="17" fill="#fff" stroke="#160a08" stroke-width="8"/></g>'

# ---- Tube 1: the beach party
_m = open('a_mugs.py').read(); exec(_m[_m.index('def shark'):_m.index('from purple')])
def dancer(g, feet, t, p, x, y, sc, hop=60, tilt=6):
    b = -hop*abs(S(t, STEP, p)); r = tilt*S(t, STEP, p+.12); q = 1+.03*S(t, 2*STEP, 2*p+.1)
    return f'<g transform="translate({x:.0f},{y}) scale({sc}) translate(-540,-1852)"><ellipse cx="540" cy="1852" rx="{330+b*.8:.0f}" ry="30" opacity=".3"/>{feet}<g transform="translate(0,{b-46:.1f}) translate(540,1810) rotate({r:.2f}) scale({1/q:.4f},{q:.4f}) translate(-540,-1810)">{g}</g></g>'
def beach(t, d=0):
    q = (2*t) % 1; go = q if (2*t) % 2 < 1 else 1-q
    bx = 300+470*go; by = 830-4*300*q*(1-q)
    o = dancer(shark(t), shoes(t, 0, '#3f6f94', 130), t, 0, 275, 1790, .47)+dancer(pin(t), shoes(t, .25, '#e0862a', 130), t, .25, 800, 1800, .47, 90, 8)
    return sky(d)+DEEP+waves(t, 1)+PALMS+sand(t)+uniq(o)+ball(bx, by, 78, 360*t)+dark(d)+glow(d, o=.25)+TH

# ---- Tube 2: the hippo stays in view while the wave rolls under it
_w = open('a_wave.py').read(); exec(_w[_w.index("W0="):_w.index('def frame')])
def surf(t, d=0):
    gr = '<linearGradient id="wv" x2="0" y2="1"><stop stop-color="#4fe6dc"/><stop offset=".5" stop-color="#14b0c4"/><stop offset="1" stop-color="#0b6f9a"/></linearGradient>'
    x = 1960+150*S(t); y = -60*max(0, S(t, 1, .1))
    w = tile(t).replace('translate(1905,', f'translate({x:.0f},{y:.0f}) rotate({-8*S(t,1,.25):.1f}) translate(0,')
    return gr+sky(d)+DEEP+waves(t, 1, .4)+PALMS+f'<g transform="translate(-985,330) scale(.80)">{uniq(w)}</g><rect y="1500" width="1080" height="420" fill="#0d86a6"/>'+''.join(f'<path d="M{-240+(k%2)*60+120*((3*t)%1):.1f} {v}'+'q30-24 60 0t60 0'*13+'" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="12"/>' for k, v in enumerate((1530, 1610, 1690, 1770, 1850)))+dark(d)+glow(d, o=.3)+TH

# ---- Tube 3: the octopus. duck = 1 leaves only its eyes and the things it holds above the water.
# up = 0 is its still position: all of it under water, with only its drink above
OB = G[8][2][len(two(ten())):]; MT = maitai()
def octopus(t, d=0, duck=0, up=1):
    dn = 1-up
    bob = 16*S(t, 2); L = 1395
    gx, gy = 34*S(t, 1), 40*S(t, 2, .1)
    la = [(330, 1640), (180, 1500), (95, 1290), (170+gx*.5, 1090), (290+gx, 960+gy), (215+gx, 830+gy)]
    under = [(330, 1960), (240, 1860), (185, 1740), (190, 1620), (240, 1530), (300, 1450+8*S(t, 2, .1))]
    la = [(x*up+u*dn, y*up+v*dn) for (x, y), (u, v) in zip(la, under)]
    toss = up*max(0, S(t, 2, .5)); hx, hy = 840-gx, 880-30*S(t, 2, .5)
    ra = [(750, 1640), (910, 1500), (995, 1290), (960, 1090), (870-gx, 1010), (hx, hy)]
    c1 = [(420, 1650), (330, 1500), (255+20*S(t, 2), 1330), (330+40*S(t, 2, .2), 1210+20*S(t, 2)), (400+40*S(t, 2, .3), 1270)]
    c2 = [(660, 1650), (770, 1500), (830-20*S(t, 2, .5), 1330), (760-40*S(t, 2, .7), 1200-20*S(t, 2, .5)), (690-40*S(t, 2, .8), 1260)]
    ra = [(x, y+840*dn) for x, y in ra]; hy += 840*dn
    sink = lambda p, k: [(x, y+k*duck*up+620*dn) for x, y in p]
    grin = '<path d="M390 960Q540 1130 690 960Q540 1030 390 960z" fill="#4a0a2a" '+K+'/>' if duck < .35 else f'<ellipse cx="540" cy="990" rx="60" ry="75" fill="#4a0a2a" {K}/>'
    body_ = f'<g transform="translate(540,{L+bob+205*duck*up+700*dn:.0f}) rotate({4*S(t):.1f}) scale(.66) translate(-540,-1150)">{straw(400,'#ffd23f',-14)}{flower(640,440,.7)}{OB}{grin}</g>'
    lx, ly = la[-1]
    drink = f'<g transform="translate({lx:.0f},{ly+20:.0f}) rotate({9*S(t,2,.2):.1f}) scale(.36) translate(-540,-1240)">{MT}</g>'
    top = f'M-20 {L+8*S(t):.0f}'+'q45-26 90 0t90 0'*7
    ring = ''.join(f'<ellipse cx="{x}" cy="{L+18}" rx="{r+14*S(t,2,p):.0f}" ry="{r*.13:.0f}" fill="none" stroke="#fff" stroke-width="16" opacity="{.85*o:.2f}"/>' for x, r, p, o in ((540, 265, 0, up), (112, 80, .3, up), (985, 80, .6, up), (300, 120, .1, dn)) if o > .02)
    drops = ''; splash = 1+3*up*dn          # Bigger while it comes up
    r = random.Random(8)
    for k in range(12):
        q = (2*t+r.random()) % 1; s = -1 if k % 2 else 1
        drops += f'<circle cx="{540+s*(300+190*q*r.uniform(.5,1.2)):.0f}" cy="{L-(170*4*q*(1-q))*r.uniform(.5,1.2)*splash:.0f}" r="{13*(1-q)+5:.0f}" fill="#d8fbff" stroke="#160a08" stroke-width="5"/>'
    front = f'<path d="{top}V1920H-20z" fill="{SEA}" opacity=".84"/><path d="{top}" fill="none" stroke="#fff" stroke-width="13" opacity=".8"/>'
    o = purple(tent(la, 100, 46, 1)+tent(ra, 100, 46, -1)+tent(sink(c1, 420), 78, 30, 1)+tent(sink(c2, 420), 78, 30, -1)+body_)
    return sky(d)+DEEP+waves(t, 1, .4)+PALMS+o+drink+ball(hx, hy-105-150*toss, 92, 360*t)+front+ring+(drops if duck < .5 and up > .12 else '')+low(t)+dark(d, .42)+glow(d, o=.45)+TH

# ---- Tube 4: the tiki sees it coming
_a = open('anim.py').read(); _t = _a[_a.index('def tiki(t):'):_a.index('def embers')]
_t = _t.replace('def tiki(t):', 'def tiki2(t,OP,LK,BL):').replace("op=.5+.5*math.sin(TAU*(2*t)-math.pi/2); op=max(0,op)**.7", 'op=OP').replace('bl=1 if not(.44<t<.56) else max(.08,abs(t-.5)/.06)', 'bl=BL').replace('look=26*S(t)', 'look=LK').replace('{fl}{m}', '{LEAN(fl)}{shade(m)}')
assert 'op=OP' in _t and 'look=LK' in _t and 'bl=BL' in _t and 'LEAN(fl)' in _t
WIND = 0        # Degrees that flames lean to the left
def LEAN(g, x=540, y=455): return f'<g transform="translate({x},{y}) skewX({WIND}) translate({-x},{-y})">{g}</g>' if WIND else g
SHADE = 0       # How far the tiki, its torches and the sand are in the dark, once the torches don't light them
def shade(g):
    # The same as dark() over a picture, but only for what's in g, so that the tiki's own fire stays bright
    if not SHADE: return g
    q = .62*SHADE; f = ''.join(f'<feFunc{c} type="linear" slope="{1-q:.3f}" intercept="{q*v/255:.4f}"/>' for c, v in (('R', 0x1a), ('G', 0x06), ('B', 0x36)))
    return f'<filter id="sh" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feComponentTransfer>{f}</feComponentTransfer></filter><g filter="url(#sh)">{g}</g>'
def torch3(x, t, p, lit, spark=None):
    # lit is the size of the flame, 0 for none. spark runs 0 to 1 as it catches.
    o = f'<circle cx="{x}" cy="900" r="{(170+18*S(t,3,p))*min(1.35,lit):.0f}" fill="#ffd84a" opacity="{.45*min(1,lit):.2f}"/>' if lit else ''
    o += f'<path d="M{x-17} 1060h34V1920h-34z" fill="#8a4a1a" {K}/><path d="M{x-30} 975Q{x-22} 915 {x} 905Q{x+22} 915 {x+30} 975z" fill="#3a2418" {K}/>'
    if lit: o += LEAN(flame(x, 985, 96*min(1.25, .4+.6*lit), 270*lit, t, p), x, 985)
    o += f'<path d="M{x-62} 960H{x+62}L{x+36} 1110H{x-36}z" fill="#c9702c" {K}/><path d="M{x-52} 1010H{x+52}M{x-44} 1060H{x+44}" stroke="#ffd27a" stroke-width="13"/>'
    if spark is not None:
        for k in range(9):
            a = math.pi*(k+.5)/9; r = 70+300*spark
            o += f'<circle cx="{x+r*math.cos(a):.0f}" cy="{930-r*math.sin(a)*1.1+120*spark*spark:.0f}" r="{24*(1-spark)+3:.0f}" fill="{["#fff4b0","#ffb52b","#ff7a1a"][k%3]}"/>'
    return o
CATCH = {88: 3/12, 992: 5/12}      # When each torch lights: on the tiki's second and third shouts
def lighting(u, x):
    q = (u-CATCH[x])/.085
    if q < 0: return 0, None
    return 1.6*sm(0, .3, q)-.6*sm(.4, 1, q), q if q < 1 else None
exec(_t)
def tikidusk(u, d, calm=False):
    # u runs 0 to 1 once: happy chanting that lights the torches, a look to the right, then a long yell
    t = 3*u
    scare = 0 if calm else sm(.52, .66, u)
    op = (max(0, .5-.5*math.cos(TAU*2*t))**.7*.75)*(1-sm(.42, .5, u))+scare*(.88+.12*S(u, 14))
    look = 26*S(t)*(1-sm(.36, .44, u))+36*sm(.36, .46, u)
    bl = max(.1, abs(u-.47)/.018) if abs(u-.47) < .018 else 1
    sh = 9*scare*S(u, 24)
    body_ = f'<g transform="translate({sh:.1f},-55)">{tiki2(t, op, look, bl)}</g>'
    return sky(d)+DEEP+waves(t, 1)+PALMS+dark(d, .66)+sand(t)+dark(d, .22)+glow(d, o=.75)+torch3(88, t, .1, *lighting(u, 88))+torch3(992, t, .6, *lighting(u, 992))+body_+embers(t)+TH
# The volcano's blast comes from the right and blows the torches out. Both GIFs are busy by then, so it's four stills.
def smoke(x, blown):
    o = ''
    for k in range(5):
        cx, cy = (x-60-95*k, 930-18*k-14*(k%2)) if blown else (x+(26 if k%2 else -22), 890-82*k)
        o += f'<circle cx="{cx}" cy="{cy}" r="{(34+9*k) if blown else (24+7*k)}" fill="#b9a3c4" stroke="#2a1838" stroke-width="7" opacity="{.85-.13*k:.2f}"/>'
    return o
def tikiblown(n):
    global WIND, SHADE
    WIND, lit, tilt, op, bl, look, SHADE = [(48, .95, -5, .9, 1, 36, .3), (66, .45, -9, .5, .1, 0, .65), (58, 0, -6, .15, .1, 0, 1), (0, 0, 0, .3, 1, -36, 1)][n]
    body_ = f'<g transform="translate(0,-55) rotate({tilt},540,1810)">{tiki2(0, op, look, bl)}</g>'
    # As dark as the other tubes' night pictures by the end
    o = sky(1)+DEEP+waves(0, 1)+PALMS+dark(1)+shade(sand(0))+glow(1, o=[.8, .6, .4, .25][n])
    torches = torch3(88, 0, .1, lit)+torch3(992, 0, .6, lit)
    o += (torches if lit else shade(torches))+body_
    if not lit: o += shade(smoke(88, n == 2)+smoke(992, n == 2))
    if n < 3: o += ''.join(f'<path d="M{x} {y}q-{w//2} -26 -{w} 0" fill="none" stroke="#ffe9c0" stroke-width="13" stroke-linecap="round" opacity="{.75-.15*n:.2f}"/>' for x, y, w in ((1040, 560, 300), (420, 640, 280), (1000, 1290, 220), (300, 1400, 240), (760, 470, 260)))
    SHADE = 0
    WIND = 0
    return o+TH

# ---- Tube 6, the volcano, and tube 5, its lava: p is a 2.4 second phase, f how far the lava has come, e the strength of the eruption
_v = open('volcano.py').read(); exec(_v[_v.index("V='M10"):_v.index('rr=random')])
V2 = 'M-120 1560Q240 1340 400 812Q450 780 520 800Q590 780 640 812Q770 1080 1140 1190V1590H-120z'
STR = [('M600 806C650 930 710 1030 800 1100S970 1200 1130 1262', 84, 0, 1), ('M535 806C560 980 510 1080 545 1230S530 1430 570 1570', 78, .04, 0), ('M480 806C460 950 410 1060 400 1190S290 1400 240 1550', 54, .08, 0)]
def stream(path, w, f, p, pulses=7):
    if f < .015: return ''
    ln = lambda c, ww: f'<path d="{path}" pathLength="1" fill="none" stroke="{c}" stroke-width="{ww:.0f}" stroke-linecap="round" stroke-dasharray="{f:.3f} 3"/>'
    o = ln('#160a08', w+26)+ln('#ff3d12', w)+ln('#ff8a1f', w*.62)+ln('#ffe45c', w*.26)
    for m in range(pulses):
        u = (m/pulses+2/pulses*p) % 1
        if u < f-.04: o += f'<path d="{path}" pathLength="1" fill="none" stroke="#fff3a8" stroke-width="{w*.24:.0f}" stroke-linecap="round" stroke-dasharray="0 {u:.3f} .045 5"/>'
    return o
def steam(pts, p, a):
    o = ''
    for n, (x, y, s) in enumerate(pts):
        for m in range(6):
            q = (m/6+2*p+n*.31) % 1
            o += f'<circle cx="{x+((m*37)%5-2)*24*s+30*S(q):.0f}" cy="{y-330*q*s:.0f}" r="{(30+62*q)*s*a:.0f}" fill="{mix("#ffffff","#ffb48a",.35*(1-q))}" opacity="{(1-q)*.8*a:.2f}"/>'
    return o
rk = random.Random(21)
ROCKS = [(rk.random(), rk.uniform(-1, 1.15), rk.uniform(.6, 1.1), rk.uniform(13, 30)) for _ in range(26)]
PUFFS = [(rk.random(), rk.uniform(-1, 1), rk.uniform(.7, 1.25)) for _ in range(20)]
def bombs(p, e, x0=520, y0=790, start=None):
    o = ''
    for off, vx, vy, r in ROCKS:
        q = (2*p+off) % 1
        if start is not None and p-q/2 < start: continue
        f = lambda q: (x0+vx*470*q, y0-vy*1900*q+(1500+500*abs(vx))*q*q)
        x, y = f(q); x2, y2 = f(max(0, q-.07))
        if y > 1560: continue
        o += f'<path d="M{x2:.0f} {y2:.0f}L{x:.0f} {y:.0f}" stroke="#ff8a1f" stroke-width="{r*1.1:.0f}" stroke-linecap="round" opacity=".7"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{mix("#fff0a0","#ff4a1a",min(1,q*1.3))}" stroke="#7a1a10" stroke-width="6"/>'
    return o
def volcano(p, d=0, e=0, r=0, f=0, start=None, flash=0):
    sh = 9*r+6*e; dx, dy = sh*math.sin(37*p*TAU), sh*.7*math.sin(29*p*TAU+1)
    heat = max(.3, r, e)
    o = sky(d)+DEEP+waves(p, 1, .5)+low(p)+dark(d, .66)
    o += f'<radialGradient id="gw"><stop stop-color="#ffb030" stop-opacity=".95"/><stop offset="1" stop-color="#ff4a1a" stop-opacity="0"/></radialGradient><circle cx="520" cy="720" r="{280+520*max(r*.5,e):.0f}" fill="url(#gw)" opacity="{.25+.65*max(r*.7,e):.2f}"/>'
    g = ''; big = max(e, .45*r); col = mix('#f3dcea', '#4a2f55', d); edge = mix('#c99ab8', '#1f1028', d)
    for i, (a0, x, z) in enumerate(PUFFS):
        q = (2*p+a0) % 1
        if i >= 8 and big < .12: continue
        a = 1 if i < 8 else big; rad = z*(24+70*q)*(1+1.25*big)*(a**.5)
        g += f'<circle cx="{520+x*(30+q*(70+330*big))+30*S(q,1,a0):.0f}" cy="{790-q*(430+120*big):.0f}" r="{rad:.0f}" fill="{col}" stroke="{edge}" stroke-width="9" opacity="{min(1,q*7)*(1-sm(.68,1,q))*(.75+.25*d):.2f}"/>'
    if e > .5:
        for a, b, z in ((.10, .16, 'M280 330L360 480L300 490L400 660'), (.60, .66, 'M790 320L710 470L775 485L680 650')):
            if a <= p % 1 <= b: g += f'<path d="{z}" fill="none" stroke="#fff6b0" stroke-width="26" stroke-linejoin="round"/><path d="{z}" fill="none" stroke="#fff" stroke-width="12"/>'
    tt = p % 1
    if e > .02: g += flame(435, 840, 150*e, 360*e, tt, .3)+flame(605, 840, 150*e, 350*e, tt, .7)+flame(520, 850, 250*e+20, 610*e, tt, 0)
    elif r > .15: g += flame(520, 835, 120*r, 150*r, tt, .1)
    g += f'<clipPath id="vc"><path d="{V2}"/></clipPath><path d="{V2}" fill="{mix("#6a3a4a","#3a1c30",d)}"/><g clip-path="url(#vc)"><path d="M400 800Q310 1300 -90 1570H400Q460 1200 450 800z" fill="#fff" opacity=".12"/><path d="M360 1010l40 60-30 80M690 1010l-34 70 40 70M230 1330l60 30M460 1330l30 70M650 1330l-20 70M860 1400l50 60" fill="none" stroke="#1c0c1a" stroke-width="15" stroke-linecap="round"/>'
    ck = 'M380 940L430 1010 410 1090 460 1160M640 960L610 1040 645 1110 600 1200M310 1200L360 1270M880 1300L850 1370 900 1440'
    g += f'<g opacity="{max(r,e):.2f}" fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="{ck}" stroke="#ff5a1a" stroke-width="22"/><path d="{ck}" stroke="#ffe45c" stroke-width="8"/></g></g>'
    shore = 'M-20 1575Q60 1500 170 1535Q260 1485 350 1550Q450 1515 540 1560Q650 1510 740 1550Q840 1485 930 1500Q1030 1450 1100 1470V1600Q900 1660 700 1625T300 1640T-20 1620z'
    g += f'<path d="{V2}" fill="none" {K}/><path d="{shore}" fill="{mix("#1d9a60","#0f5a4a",d)}" {K}/>'
    for path, w, dl, _ in STR: g += stream(path, w*(.95+.4*f), sm(dl, .85+dl, f), p)
    g += f'<ellipse cx="520" cy="812" rx="122" ry="30" fill="{mix("#5a1a20","#ff7a1a",heat)}" {K}/><ellipse cx="520" cy="816" rx="{84+18*heat:.0f}" ry="17" fill="{mix("#c23a1a","#ffe45c",heat)}"/>'
    if e > .02: g += f'<ellipse cx="520" cy="798" rx="{100*e:.0f}" ry="{56*e:.0f}" fill="#ffe45c"/>'+bombs(p, e, start=start)
    a = sm(.82, 1, f)
    if a > .05: g += steam([(240, 1590, .5), (575, 1610, .55)], p, a)
    o += f'<g transform="translate({dx:.1f},{dy:.1f})">{g}</g>{PALMS}'
    if flash: o += f'<rect width="1080" height="1920" fill="#fff3b0" opacity="{flash:.2f}"/>'
    return o+TH
# The parrot on the rock. s is how far through lava-arrives we are: it sunbathes, gets a fright, and flies off
_i = G[2][2].index('<path d="M205 860'); WING = two(G[2][2][_i:G[2][2].index('<g transform="translate(1080,0)', _i)])
assert WING in G[2][2]
SHADES = '<path d="M205 610H875" stroke="#160a08" stroke-width="34"/>'+two(f'<path d="M225 600H500Q510 760 370 765Q235 760 225 600z" fill="#1d1230" {K}/><path d="M275 640l70 0-50 70z" fill="#ff5fa0"/>')
def sunbather(s):
    if s > .76: return ''
    fright, u = sm(.34, .39, s), max(0, min(1, (s-.45)/.29))
    x = 400+1050*u**1.4; y = 1352-110*math.sin(math.pi*max(0, min(1, (s-.35)/.10)))-620*u**.8+22*math.sin(TAU*7*u)
    lean = -13*(1-fright)+20*sm(0, .3, u)
    lei = ''.join(f'<g transform="translate({540+k*76},{1010-abs(k)**1.7*16:.0f}) rotate({k*14})">{flower(0,0,.62,["#ff3f74","#ffd23f","#fff6e2"][k%3])}</g>' for k in range(-4, 5))
    wing = WING
    if fright > .4:
        a = 48*math.sin(TAU*s*NB/4)            # One flap every 4 frames
        wing = two(f'<g transform="rotate({a:.1f},260,930)"><path d="M290 850C80 740-140 790-330 960C-220 985-200 1040-110 1035C-90 1100 0 1110 60 1080C140 1150 240 1130 300 1060z" fill="#1f7fe0" {K}/><path d="M-190 925Q-60 930 60 990M-70 880Q80 890 190 960" stroke="#ffd23f" stroke-width="26" fill="none"/></g>')
    face = SHADES if fright < .5 else two('<circle cx="385" cy="630" r="92" fill="#fff" '+K+'/><circle cx="400" cy="632" r="26" fill="#160a08"/>')+f'<path d="M455 700Q540 660 625 700Q640 900 540 910Q440 900 455 700z" fill="#ffc22e" {K}/><ellipse cx="540" cy="810" rx="50" ry="62" fill="#4a0a12"/>'
    alarm = '' if not .36 < s < .47 else ''.join(f'<path transform="rotate({a},540,700)" d="M540 60V-90" stroke="#fff6b0" stroke-width="46" stroke-linecap="round"/>' for a in (-50, -25, 25, 50))
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({lean:.1f}) scale(.36) translate(-540,-1810)">{G[2][1]}{wing if fright > .4 else ""}{G[2][2].replace(WING, wing if fright <= .4 else "")}{lei}{face}{alarm}</g>'
def leftdrink(f1):
    # The coconut it forgot: the lava picks it up and carries it over the edge
    if f1 > .97: return ''
    q = sm(.52, .97, f1); x = 590+(100*q); y = 1368+(70*min(1, q*2))+260*max(0, q-.5)*2
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({50*q:.0f}) scale(.36) translate(-540,-1700)">{coco()}</g>'+(flame(x, y-50, 70*q, 150*q, (3*q) % 1, .2) if q > .05 else '')
RIVER = 'M-80 1290C90 1310 170 1390 330 1395S520 1440 590 1450S690 1500 690 1690'
RIVER2 = 'M330 1395C350 1480 260 1530 280 1600S230 1690 235 1760'
LEDGE = 'M-20 1200Q120 1215 220 1300Q380 1320 500 1370Q640 1380 740 1430Q800 1500 790 1600L830 1735Q600 1790 400 1765T-20 1800z'
def lavaflow(p, d=0, e=0, f=0, start=None, flash=0, s=0):
    # The same mountainside, further down: the stream comes in from the side and falls into the sea
    sh = 4*e*math.sin(37*p*TAU)
    o = sky(d)+DEEP+waves(p, 1, .5)+low(p)+dark(d, .66)+glow(e, -150, 900, 1150, .8)
    if e > .3:
        for k, (off, vx, vy, r) in enumerate(ROCKS[:9]):
            q = (p+off) % 1
            if start is not None and p-q < start: continue
            x = lambda q: -80+(520+90*k)*q
            y = lambda q: 760-900*vy*q+1750*q*q
            if y(q) < 1700: o += f'<path d="M{x(max(0,q-.08)):.0f} {y(max(0,q-.08)):.0f}L{x(q):.0f} {y(q):.0f}" stroke="#ff8a1f" stroke-width="{r*1.2:.0f}" stroke-linecap="round" opacity=".75"/><circle cx="{x(q):.0f}" cy="{y(q):.0f}" r="{r*1.15:.0f}" fill="{mix("#fff0a0","#ff4a1a",q)}" stroke="#7a1a10" stroke-width="6"/>'
    g = PALMS+f'<clipPath id="lc"><path d="{LEDGE}"/></clipPath><path d="{LEDGE}" fill="{mix("#6a3a4a","#3a1c30",d)}"/><g clip-path="url(#lc)"><path d="M-20 1200Q120 1215 220 1300Q380 1320 500 1370Q640 1380 740 1430L700 1480Q400 1400 -20 1290z" fill="#fff" opacity=".12"/><path d="M90 1450l60 60-30 70M430 1530l-30 80 40 50M560 1560l30 90M120 1660l70 40" fill="none" stroke="#1c0c1a" stroke-width="15" stroke-linecap="round"/></g><path d="{LEDGE}" fill="none" {K}/><path d="M-20 1235Q70 1180 130 1245Q200 1240 230 1300Q100 1300 -20 1275z" fill="{mix("#1d9a60","#0f5a4a",d)}" {K}/>'
    f1, f2 = sm(0, .8, f), sm(.55, 1, f)
    if f2 > .02: g += f'<ellipse cx="690" cy="1720" rx="{270*f2:.0f}" ry="{52*f2:.0f}" fill="#ff5a1a" opacity=".55"/><ellipse cx="690" cy="1715" rx="{175*f2:.0f}" ry="{32*f2:.0f}" fill="#ffd23f"/>'
    # Dimmed a little less than the sky, so it still shows up at night
    if s < 1: g += f'<g style="filter:brightness({1-.22*d:.2f})">{sunbather(s)}</g>'
    g += stream(RIVER2, 70, f2, p, 5)+stream(RIVER, 128, f1, p, 8)
    if s < 1: g += leftdrink(f1)
    a = sm(.75, 1, f)
    if a > .05: g += steam([(700, 1700, 1.15), (240, 1765, .65)], p, a)
    if e > .3:
        r = random.Random(5)
        for k in range(16):
            h = r.random(); q = (p*(1+k % 2)+h) % 1; g += f'<circle cx="{r.randint(0,1080)+60*S(q,1,h):.0f}" cy="{1500-1150*q:.0f}" r="{12*(1-q)+4:.0f}" fill="{r.choice(["#ffe45c","#ffb52b","#ff7a1a"])}" opacity="{min(1,(1-q)*2)*e:.2f}"/>'
    o += f'<g transform="translate({sh:.1f},0)">{g}</g>'
    if flash: o += f'<rect width="1080" height="1920" fill="#fff3b0" opacity="{.5*flash:.2f}"/>'
    return o+TH

# The volcano is on the far right and its lava runs left, so both are drawn the other way round
def flip(f): return lambda *a, **k: f'<g transform="translate(1080,0) scale(-1,1)">{f(*a, **k)}</g>'
volcano, lavaflow = flip(volcano), flip(lavaflow)

# ---- The pieces. The builds end exactly where the loops start.
NB, NL = 50, 30
def build(i):
    s = i/NB; p = (i-NB)/NL
    r = sm(.02, .3, s)*(1-sm(.36, .44, s)); e = sm(.34, .46, s)
    return dict(p=p, d=1, e=e, start=(.36*NB-NB)/NL, flash=round(max(0, 1-abs(s-.39)/.03)*.8, 2)), r, s
def vbuild(i): k, r, s = build(i); return volcano(r=r, f=sm(.42, .96, s), **k)
def lbuild(i): k, r, s = build(i); return lavaflow(f=sm(.58, .99, s), s=s, **k)
# Up out of the water and juggling. Then, as it gets dark, down to its eyes for a look, and under again
def oplay(i): u = i/60; return octopus(u, up=sm(.03, .27, u))
def odusk(i): u = i/60; return octopus(u % 1, steps(sm(.08, .8, u)), sm(.42, .56, u), 1-sm(.76, .94, u))
PIECES = {
    'beach-party': (48, lambda i: beach(i/48)), 'hippo-surf': (48, lambda i: surf(i/48)),
    'octopus-play': (60, oplay), 'octopus-hide': (60, odusk),
    'tiki-dusk': (72, lambda i: tikidusk(i/72, steps(sm(.12, .85, i/72)))),
    'volcano-erupts': (NB, vbuild), 'volcano-rages': (NL, lambda i: volcano(i/NL, 1, 1, 0, 1)),
    'lava-arrives': (NB, lbuild), 'lava-flows': (NL, lambda i: lavaflow(i/NL, 1, 1, 1, s=1)),
}
DRAW = {'beach': lambda D: beach(0, D), 'hippo': lambda D: surf(0, D), 'octopus': lambda D: octopus(0, D, up=0), 'tiki': lambda D: tikidusk(0, D, True),
        'volcano': lambda D: volcano(-NB/NL, D), 'lava': lambda D: lavaflow(-NB/NL, D)}
# The octopus and the tiki don't need a night picture, their GIFs end in the dark
STILLS = {f'{n}-{w}': (lambda n=n, D=D: DRAW[n](D)) for w, D in (('day', 0), ('dusk', .5), ('night', 1)) for n in DRAW if not (D == 1 and n in ('octopus', 'tiki'))}
# At dawn its torches are out, so it's as dark as the rest
def tikidawn():
    global SHADE
    SHADE = .5
    o = sky(.5)+DEEP+waves(0, 1)+PALMS+dark(.5)+shade(sand(0)+torch3(88, 0, .1, 0)+torch3(992, 0, .6, 0))+glow(.5, o=.25)+f'<g transform="translate(0,-55)">{tiki2(0, 0, 0, 1)}</g>'+embers(0)+TH
    SHADE = 0
    return o
STILLS['tiki-dusk'] = tikidawn
STILLS.update({f'tiki-blown-{k+1}': (lambda k=k: tikiblown(k)) for k in range(4)})

async def shoot(jobs):
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome')
        async def worker(mine):
            g = await b.new_page(viewport=dict(width=1080, height=1920), device_scale_factor=.25)
            for path, f in mine:
                await g.set_content('<style>*{margin:0}svg{display:block}</style>'+defs+f()+'</svg>')
                im = Image.open(io.BytesIO(await g.screenshot())).convert('RGB').resize((135, 240), 3)
                os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
        await asyncio.gather(*(worker(jobs[k::4]) for k in range(4)))
        await b.close()
if __name__ == '__main__':
    out, want = sys.argv[1], sys.argv[2:]
    test, half = '--test' in want, '--half' in want; want = [w for w in want if w not in ('--test', '--half')]
    jobs = []
    for n, (count, f) in PIECES.items():
        if want and n not in want: continue
        for i in ([round(k*(count-1)/5) for k in range(6)] if test else range(count)):
            if test or not half: jobs.append((f'{out}/{n}/{i:03d}.png', lambda f=f, i=i: f(i)))
            elif i % 2 == 0: jobs.append((f'{out}/{n}/{i//2:03d}.png', lambda f=f, i=i: f(i)))
    if not want or 'stills' in want: jobs += [(f'{out}/stills/{n}.png', f) for n, f in STILLS.items()]
    asyncio.run(shoot(jobs))
