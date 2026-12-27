"""Draws the "octopus family" scene for scene-previewer, by moving the family album's own artwork (fam.py).
Run from this folder:
    python3 scene_octopus.py OUTDIR [--full] [--test] [piece ...]      frames go to OUTDIR/piece/000.png
Needs Playwright and Pillow, and uses the installed Google Chrome. 6.25 frames a second, or 12.5 with --full."""
import sys, os, io, re, math, random, asyncio, itertools
from PIL import Image
FPS = 6.25
_s = open('fam.py').read(); _s = _s[:_s.index('w=world()')]
def sub(a, b, n=1):
    global _s
    assert _s.count(a) == n, (_s.count(a), a)
    _s = _s.replace(a, b)

# ---- Hooks, so the characters can move and react. With nothing set they're drawn exactly as in the album.
sub('L845 1780H235z', 'L845 1780V2500H235V1780z')            # More shirt, for when they're lifted up
sub('width="200" height="760"', 'width="200" height="1500"')
sub('M{x} 1050V1790', 'M{x} 1050V2500'); sub('M{x+58} 1050V1790', 'M{x+58} 1050V2500'); sub('range(1130,1780,120)', 'range(1130,2500,120)'); sub('M540 1200V1790', 'M540 1200V2500')
sub('for y in range(1110,1500,82))', 'for y in range(1110,1500,82))+MORE_DYE')
sub("return f'''{back}{limb(arm", "return f'''{HEAD(back)}{limb(arm")
sub('{hand(168,830,skin,a)}', '{hand(168,830,skin,a+E["wave"])}')
sub('{leiN()}{ears}<path d="{face}"', '{leiN()}<g transform="rotate({E["head"]:.2f},540,1040)">{ears}<path d="{face}"')
sub('{feat}{front}{obj}', '{feat}{front}{E["over"]}</g>{obj}{SPLASH()}')
sub('YOUNG,back,front,ey(436)+ey(644)+brow', 'YOUNG,PONY(back),front,WIDE(ey(436),436)+WIDE(ey(644),644)+UP(brow)')
sub('NOSE(\'#cf8a68\')+grin(120,868,64,8,\'#d9777a\')+sg', 'NOSE(\'#cf8a68\')+grin(120,868,64,8,\'#d9777a\')+SHADES(sg)')
sub("skin='#f5bc96')+brow+", "skin='#f5bc96')+UP(brow)+")
sub("'#f0ad8a')+brow+NOSE('#b9704f',1.15)+mouth+gl", "'#f0ad8a')+UP(brow)+NOSE('#b9704f',1.15)+MOUTH(mouth,96,872,66,'#c0605a')+GLASSES(gl)")
sub('<circle cx="5010" cy="900" r="185"', '@IRIS@<circle cx="5010" cy="900" r="185"')
sub('<circle cx="5080" cy="985" r="24" fill="#fff" opacity=".85"/>', '<circle cx="5080" cy="985" r="24" fill="#fff" opacity=".85"/>@LID@')
sub('{eye1}<g transform="translate({2*CX},0) scale(-1,1)">{eye1}</g>{lei}', '{EYE(eye1,0)}<g transform="translate({2*CX},0) scale(-1,1)">{EYE(eye1,1)}</g>{lei}')
_r = random.Random(9)
MORE_DYE = ''.join(f'<ellipse transform="rotate({_r.randint(0,180)},{x},{y})" cx="{x}" cy="{y}" rx="{_r.randint(34,70)}" ry="{_r.randint(18,36)}" fill="{_r.choice(["#a65fd6","#b77be0","#9db36a"])}"/>' for x in range(250, 860, 95) for y in range(1520, 2300, 82))
exec(_s)
from purple import purple

REST = dict(dx=0, dy=0, rot=0, head=0, wave=0, tip=0, mouth='', open=0, wide=0, shut=0, pony=0, shades=0, tilt=0, splash=None, juice='#fff', over='')
E = dict(REST)
def HEAD(g): return f'<g transform="rotate({E["head"]:.2f},540,1040)">{g}</g>'
def PONY(g): return f'<g transform="rotate({E["pony"]:.1f},740,440)">{g}</g>'
def UP(g): return f'<g transform="translate(0,{-34*E["wide"]:.0f})">{g}</g>'
def closed(x): return f'<path d="M{x-54} 712Q{x} 640 {x+54} 712" fill="none" stroke="#160a08" stroke-width="22" stroke-linecap="round"/>'
def WIDE(g, x):
    if E['shut']: return closed(x)
    k = 1+.24*E['wide']; return f'<g transform="translate({x},702) scale({k:.3f}) translate({-x},-702)">{g}</g>'
_eyes, _grin = eyes, grin
def eyes(col, r=1, lash=0, lid=0, skin=''):
    if E['shut']: return closed(440)+closed(640)
    w = E['wide']; return goggle(col, r*(1+.26*w)) if w >= .4 else _eyes(col, r, lash, lid, skin)
def goggle(col, r): return ''.join(f'<ellipse cx="{x}" cy="690" rx="{50*r:.0f}" ry="{50*r:.0f}" fill="#fff" stroke="#160a08" stroke-width="12"/><circle cx="{x}" cy="690" r="{24*r:.0f}" fill="{col}"/><circle cx="{x}" cy="690" r="{13*r:.0f}" fill="#160a08"/><circle cx="{x-9}" cy="680" r="9" fill="#fff"/>' for x in (436, 644))
def MOUTH(default, w, y, h, lip):
    o, m = E['open'], E['mouth']
    if not m or o < .05: return default
    if m == 'oh':
        rx, ry = 34+18*o, 26+36*o
        return f'<ellipse cx="540" cy="{y+44}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#5a1020" stroke="{lip}" stroke-width="30"/><ellipse cx="540" cy="{y+44}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#5a1020" stroke="#160a08" stroke-width="10"/><path d="M0 0"/>'
    if m == 'wobble':
        p = f'M{540-w} {y+40}q{w/4} -52 {w/2} 0t{w/2} 0t{w/2} 0t{w/2} 0'
        return f'<path d="{p}" fill="none" stroke="#160a08" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/><path d="M0 0"/>'
    ww = w*(1-.12*o); top = y-22; H = min(990-top, h*(.9+1.6*o))
    p = f'M{540-ww:.0f} {top}Q540 {top+24} {540+ww:.0f} {top}Q{540+ww:.0f} {top+H:.0f} 540 {top+H:.0f}Q{540-ww:.0f} {top+H:.0f} {540-ww:.0f} {top}z'
    return f'<clipPath id="b"><path d="{p}"/></clipPath><path d="{p}" fill="#5a1020" stroke="{lip}" stroke-width="28" stroke-linejoin="round"/><g clip-path="url(#b)"><rect x="{540-ww:.0f}" y="{top-10}" width="{2*ww:.0f}" height="46" fill="#fff"/><ellipse cx="540" cy="{top+H:.0f}" rx="{ww*.62:.0f}" ry="{H*.36:.0f}" fill="#ff6f86"/></g><path d="{p}" fill="none" stroke="#160a08" stroke-width="11" stroke-linejoin="round"/><path d="M0 0"/>'
def grin(w=150, y=850, h=100, n=8, lip='#c9525a'): return MOUTH(_grin(w, y, h, n, lip), w, y, h, lip)
def SHADES(g):
    # They fly up off his nose, and there are wide eyes underneath
    if E['shades'] < 1: return g
    E['over'] = f'<g transform="translate(0,{-E["shades"]:.0f}) rotate({E["tilt"]:.1f},540,690)">{g}</g>'     # Over his hair
    return goggle('#6b4426', 1.12)
def GLASSES(g): return f'<g transform="translate(0,{E["shades"]:.0f}) rotate({E["tilt"]:.1f},540,690)">{g}</g>'
def SPLASH():
    q = E['splash']
    if q is None: return ''
    o = ''; r = random.Random(4)
    for k in range(9):
        a, v = r.uniform(-1, 1), r.uniform(.6, 1.15); z = (q+k*.21) % 1
        o += f'<circle cx="{890+a*230*z:.0f}" cy="{900-v*620*z*(1-z)*1.6+260*z*z:.0f}" r="{24*(1-.5*z):.0f}" fill="{E["juice"]}" stroke="#160a08" stroke-width="9"/>'
    return o

# ---- The tentacles hold on to whoever they've got: the coils move with them, and the rest of the arm follows
def tf(e, x, y, k=1):
    a = math.radians(e['rot']*k); u, v = x-540, y-1500
    return 540+u*math.cos(a)-v*math.sin(a)+e['dx']*k, 1500+u*math.sin(a)+v*math.cos(a)+e['dy']*k
def grip(e, pts, ks):
    n = len(pts); o = []
    for i, ((x, y), k) in enumerate(zip(pts, ks)):
        x, y = tf(e, x, y, k); c = max(0, i-(n-5))/4     # The tip curls and uncurls
        o.append((x+46*c*e['tip'], y-30*c*e['tip']))
    return o
def cut(e, panel, y0, i, x0=-3000):
    p = ' '.join(f'{panel*P0+x:.0f},{y:.0f}' for x, y in (tf(e, *q) for q in ((x0, y0), (4000, y0), (4000, 4000), (x0, 4000))))
    return f'<clipPath id="{i}"><polygon points="{p}"/></clipPath>'
# The arm that holds tube 1 runs through the bottom of tube 2 on its way there, so a lift travels along it and
# fades out towards the octopus. The part in tube 2 has to be drawn with tube 1's pose, or the two don't meet.
def coilB(e):
    y = lambda k: e['dy']*k
    return tent(W(2, (600, 1800), (0, 1700))+W(1, (1400, 1560), (1000, 1660+y(.26)), (400, 1590+y(.58)))+W(0, (1700, 1500+y(.68)), (1080, 1590+y(.76)))
                +W(0, *grip(e, [(620,1590),(210,1500),(70,1260),(260,1060),(800,1000),(975,780),(940,540),(800,430),(690,500),(740,610)], [1]*10)), 290, 58, 1)
def coilA(e): return tent(W(2, (500, 1650), (100, 1570))+W(1, *grip(e, [(1500,1580),(1050,1450),(560,1440),(200,1370),(66,1180),(230,1010),(800,960),(990,760),(960,520),(840,420),(735,480),(770,590)], [0,.2]+[1]*10)), 300, 56, 1)
def frontB(e, i): return cut(e, 0, 1370, i).replace('</clipPath>', f'<rect x="{P0-500}" y="1000" width="9000" height="3000"/></clipPath>')+f'<g clip-path="url(#{i})">{coilB(e)}</g>'
def frontA(e, i): return cut(e, 1, 1300, i, -1160)+f'<g clip-path="url(#{i})">{coilA(e)}</g>'
def swap(e): return dict(e, dx=-e['dx'], rot=-e['rot'])      # The arms on the right are mirrored
def who(e, f):
    global E
    E = {**REST, **e}; g = f(); E = dict(REST)
    return f'<g transform="translate({e["dx"]:.1f},{e["dy"]:.1f}) rotate({e["rot"]:.2f},540,1500)">{g}</g>'

# ---- The octopus's moods: its usual grin, flat, asleep, or laughing
MOOD, HA = 'grin', 0      # HA is how far up it is in a laugh, 0 to 1
GRIN = 'M4640 1290Q5290 1560 5940 1560Q6590 1560 7240 1290Q6900 1790 5940 1800Q4980 1790 4640 1290z'
_head = head
def head():
    g = _head()
    if MOOD == 'grin': return g
    end = f'<path d="{GRIN}" fill="none" {K}/>'
    i, j = g.index(f'<path d="{GRIN}"'), g.index(end)+len(end)
    if MOOD in ('flat', 'asleep'):
        jaw = '<path d="M4790 1400Q5100 1375 5400 1395T5940 1395T6480 1395T7090 1400" fill="none" stroke="#160a08" stroke-width="44" stroke-linecap="round"/><path d="M4900 1500Q5150 1530 5400 1515M6980 1500Q6730 1530 6480 1515" fill="none" stroke="#3a1070" stroke-opacity=".5" stroke-width="26" stroke-linecap="round"/>'
        return g[:i]+jaw+g[j:]
    v = lambda lo, hi: lo+(hi-lo)*HA
    top, sag, low, x, u, dy = v(1270, 1190), v(150, 140), v(1780, 1880), v(4680, 4600), v(4800, 4640), v(15, -45)
    m = f'M{x:.0f} {top:.0f}Q5290 {top+sag:.0f} 5940 {top+sag:.0f}Q6590 {top+sag:.0f} {2*CX-x:.0f} {top:.0f}Q{2*CX-u:.0f} {low-20:.0f} 5940 {low:.0f}Q{u:.0f} {low-20:.0f} {x:.0f} {top:.0f}z'
    teeth = ''.join(f'<path d="M{x} {top+sag*(1-((5940-x-75)/1300)**2)-26:.0f}h150l-75 165z" fill="#fff" stroke="#160a08" stroke-width="12" stroke-linejoin="round"/>' for x in range(4760, 7100, 172))
    jaw = f'<path d="{m}" fill="#4a0a2a" {K}/><clipPath id="mm"><path d="{m}"/></clipPath><g clip-path="url(#mm)"><ellipse cx="4990" cy="1680" rx="330" ry="190" fill="#ff5d9a"/><ellipse cx="6890" cy="1680" rx="330" ry="190" fill="#ff5d9a"/>{teeth}</g><path d="{m}" fill="none" {K}/>'
    return f'<g transform="translate(0,{dy})">{g[:i]+jaw+g[j:]}</g>'
def MOODY(g, i):
    if MOOD == 'asleep':
        return '<ellipse cx="4960" cy="880" rx="312" ry="322" fill="#3d1080"/><circle cx="4960" cy="880" r="275" fill="#7a2cc8" '+K+'/><path d="M4722 925Q4960 1085 5198 925" fill="none" stroke="#160a08" stroke-width="44" stroke-linecap="round"/><path d="M4770 1005l-44 52M4872 1048l-22 62M5048 1048l22 62M5150 1005l44 52" stroke="#160a08" stroke-width="24" stroke-linecap="round"/><path d="M4690 545Q4960 500 5240 555" fill="none" stroke="#160a08" stroke-width="54" stroke-linecap="round"/>'
    if MOOD == 'flat':       # Heavy, level lids and brows
        a = g.index('<path d="M4640 800'); y = 825+290*SHUT; w = math.sqrt(max(0, 275**2-(y-880)**2))
        return g[:a]+f'<clipPath id="fl{i}"><circle cx="4960" cy="880" r="275"/></clipPath><rect x="4600" y="560" width="720" height="{y-560:.0f}" clip-path="url(#fl{i})" fill="#7a2cc8"/><path d="M{4960-w:.0f} {y:.0f}H{4960+w:.0f}" stroke="#160a08" stroke-width="26" stroke-linecap="round"/><path d="M4690 525Q4960 490 5240 535" fill="none" stroke="#160a08" stroke-width="54" stroke-linecap="round"/>'
    # Squeezed shut, with a tear
    up = round(30*HA)
    return f'<path d="M4700 {930-up}Q4960 {600-up} 5230 {930-up}" fill="none" stroke="#160a08" stroke-width="58" stroke-linecap="round"/><path d="M4750 1010Q4960 930 5180 1010" fill="none" stroke="#3a1070" stroke-opacity=".5" stroke-width="26" stroke-linecap="round"/><path d="M4660 {600-up}Q4900 {470-up} 5200 {585-up}" fill="none" stroke="#160a08" stroke-width="54" stroke-linecap="round"/><path d="M4640 {960+up}q-62 92 0 116q62-24 0-116z" fill="#9fe8ff" stroke="#160a08" stroke-width="13"/>'

# ---- The octopus's eyes. look runs from -1, at the left, to 1. None is the album's own, straight ahead
LOOK, SHUT = None, 0
def EYE(g, mirrored):
    if MOOD != 'grin': g = MOODY(g, mirrored)
    x = 0 if LOOK is None else (LOOK*(-1 if mirrored else 1)*92-50); i = f'ey{mirrored}'
    lid = f'<rect x="4600" y="560" width="720" height="{45+560*SHUT:.0f}" fill="#7a2cc8"/><path d="M4600 {605+560*SHUT:.0f}Q4960 {605+560*SHUT+70:.0f} 5320 {605+560*SHUT:.0f}V560H4600z" fill="#7a2cc8" stroke="#160a08" stroke-width="22"/>' if SHUT and MOOD == 'grin' else ''
    return g.replace('@IRIS@', f'<clipPath id="{i}"><circle cx="4960" cy="880" r="268"/></clipPath><g clip-path="url(#{i})"><g transform="translate({x:.0f},0)">').replace('@LID@', f'</g>{lid}</g>')

_w = open('fam.py').read(); _w = _w[_w.index('def world():'):_w.index('w=world()')]
for a, b in (("{armBback()}{mir(armBback())}{A2()}{mir(A2())}{at(0,p_jack())}{at(5,p_four())}", "{coilB(e[0])}{mir(coilB(swap(e[5])))}{coilA(e[1])}{mir(coilA(swap(e[4])))}{at(0,who(e[0],p_jack))}{at(5,who(e[5],p_four))}"),
             ("{at(1,p_two())}{at(4,p_three())}", "{at(1,who(e[1],p_two))}{at(4,who(e[4],p_three))}"),
             ("{armBfront()}{mir(armBfront())}{armA()}{mir(armA())}", "{frontB(e[0],'fb0')}{mir(frontB(swap(e[5]),'fb5'))}{frontA(e[1],'fa1')}{mir(frontA(swap(e[4]),'fa4'))}"),
             ("def world():", "def world(e):")):
    assert _w.count(a) == 1, a
    _w = _w.replace(a, b)
exec(_w)
def picture(panel, pose=None, look=-1, shut=0, beside=None, mood='grin', ha=0):
    # beside is the pose of whoever is on the outer tube next to this one, at the same moment
    global LOOK, SHUT, MOOD, HA
    LOOK, SHUT, MOOD, HA = look, shut, mood, ha
    e = {k: dict(REST) for k in range(6)}
    if pose: e[panel].update(pose)
    if beside: e[{1: 0, 4: 5}[panel]].update(beside)
    # Element ids are reused from character to character, so number them, as fam.py does
    c = itertools.count(); cur = {k: k for k in ('b', 'mo', 'pc', 'om')}; out = ''
    for q in re.split(r'(<clipPath id="(?:b|mo|pc)">|<linearGradient id="om")', world(e)):
        m = re.fullmatch(r'<clipPath id="(b|mo|pc)">|<linearGradient id="(om)"', q)
        if m: k = m[1] or m[2]; cur[k] = f'{k}{next(c)}'; out += q.replace(f'id="{k}"', f'id="{cur[k]}"')
        else: out += re.sub(r'url\(#(b|mo|pc|om)\)', lambda z: f'url(#{cur[z[1]]})', q)
    return defs.replace('viewBox="0 0 1080 1920"', f'viewBox="{panel*P0} 0 1080 1920"')+purple(out)+'</svg>'

# ---- What happens to each of them. Numbers are frames, 6.25 a second. With --full there are halves too
N = 48
def key(i, *ks):
    if i <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if i <= b: q = (i-a)/(b-a); return x+(y-x)*q*q*(3-2*q)
    return ks[-1][1]
def hop(i, a, b): return math.sin(math.pi*max(0, min(1, (i-a)/(b-a))))
def wavy(i, *spans): return 22*math.sin(i*math.pi/2) if any(a <= i <= b for a, b in spans) else 0
def kid1(i):
    # Up and down like a lift, twice behind the bar. His sunglasses stay up in the air each time he drops
    dy = key(i, (4,0), (6,46), (10,-150), (13,-140), (17,235), (20,220), (24,-150), (27,-140), (31,215), (33,205), (37,-80), (41,14), (44,0))
    m = ('oh', key(i, (4,0), (7,1))) if i < 11 else ('yell', key(i, (36,1), (41,0)))
    return dict(dy=dy, dx=key(i, (10,0), (17,30), (24,-30), (31,24), (40,0)), rot=key(i, (6,0), (10,-5), (17,6), (24,-6), (31,6), (37,-3), (43,0)), head=key(i, (6,0), (10,7), (17,-8), (24,8), (31,-8), (38,4), (43,0)),
                mouth=m[0], open=m[1], shades=135*max(hop(i, 13, 23), hop(i, 27, 36)), tilt=10*hop(i, 13, 23)-12*hop(i, 27, 36),
                wave=wavy(i, (9, 38), (42, 46)), tip=math.sin(i*.7)*key(i, (3,0), (8,1), (38,1), (44,0)), splash=i*.13 if 14 <= i <= 36 else None, juice='#d8fbff')
def kid2(i):
    # Swung from side to side, and loving it
    dx = key(i, (7,0), (11,-120), (16,125), (21,-125), (26,125), (31,-110), (36,60), (40,-20), (44,0))
    m = ('oh', key(i, (3,0), (6,1))) if i < 9 else ('yell', key(i, (37,1), (42,0)))
    vel = key(i+1, (7,0), (11,-120), (16,125), (21,-125), (26,125), (31,-110), (36,60), (40,-20), (44,0))-dx
    return dict(dx=dx, dy=key(i, (3,0), (7,-70), (36,-60), (44,0))+.25*abs(dx), rot=dx*.11, head=-dx*.055, pony=max(-38, min(38, vel*.7)), mouth=m[0], open=m[1],
                wide=key(i, (3,0), (6,1), (13,1), (15,0)), shut=int(16 <= i <= 38), wave=wavy(i, (9, 40)), tip=math.sin(i*.8)*key(i, (3,0), (8,1), (38,1), (44,0)))
def adult1(i):
    # Hoisted, tipped one way, then the other, then a quick dunk
    m = ('oh', key(i, (3,0), (6,1), (22,1))) if i < 15 else ('yell', key(i, (36,1), (42,0)))
    rot = key(i, (8,0), (13,-17), (16,-16), (21,17), (24,16), (29,0), (44,0))
    return dict(rot=rot, dx=rot*1.5, dy=key(i, (3,0), (7,-140), (24,-120), (29,-130), (32,185), (34,175), (38,-60), (43,0)), head=-rot*.35, mouth=m[0], open=m[1],
                wide=max(key(i, (3,0), (6,1), (15,1), (17,0)), key(i, (28,0), (30,1), (35,1), (38,0))), shut=int(18 <= i <= 27), wave=wavy(i, (8, 38)),
                tip=math.sin(i*.75)*key(i, (3,0), (8,1), (38,1), (44,0)), splash=i*.13 if 11 <= i <= 34 else None, juice='#6fe3c6')
def adult2(i):
    # Shaken like a cocktail until the glasses hang off, held up for a look, and dropped along with the other one
    k = key(i, (5,0), (8,1), (20,1), (23,0)); s = -math.cos(math.pi*i)     # From side to side every frame
    m = ('oh', key(i, (3,0), (6,1))) if i < 8 else ('wobble', 1) if i < 22 else ('yell', key(i, (36,1), (42,0)))
    return dict(dx=62*s*k, rot=5*s*k+key(i, (22,0), (25,9), (29,-9), (34,5), (42,0)), dy=key(i, (3,0), (7,-50), (21,-40), (24,-150), (28,-150), (32,150), (35,140), (39,-30), (43,0)), head=-7*s*k+key(i, (24,0), (28,-6), (33,6), (40,0)),
                mouth=m[0], open=m[1], wide=key(i, (3,0), (6,1), (32,1), (37,0)), shades=key(i, (8,0), (20,78), (35,78), (39,0)), tilt=key(i, (8,0), (20,17), (35,17), (39,0)),
                wave=30*s*k+wavy(i, (24, 38)), tip=math.sin(i*.9)*key(i, (3,0), (8,1), (38,1), (44,0)), splash=i*.17 if 8 <= i <= 30 else None, juice='#ff9a3c')
NE = 10
def eyes_at(i):
    lids = [0, 0, 0, .45, 1, 1, .5, 0, 0, 0, 0]; k = int(i)
    return key(i, (1,-1), (3,-.55), (5,.55), (7,1)), lids[k]+(lids[k+1]-lids[k])*(i-k)
def glance(panel):
    def f(i): look, shut = eyes_at(i); return picture(panel, look=look, shut=shut)
    return f
def wake(panel):
    # Lids up, nearly asleep again, a blink, and then it sees the kids
    def f(i):
        if i < 1 or 6 <= i < 7: return picture(panel, mood='asleep')
        if i >= 10: return picture(panel)
        return picture(panel, mood='flat', look=key(i, (7,0), (9,-1)), shut=key(i, (1,.85), (3,.35), (4,.35), (6,.9)) if i < 6 else key(i, (7,.6), (8,0)))
    return f
def doze(panel):
    # Pleased with itself, then its lids get heavy
    def f(i):
        if i < 4: return picture(panel, look=1)
        if i >= 10: return picture(panel, mood='asleep')
        return picture(panel, mood='flat', look=key(i, (4,1), (8,0)), shut=key(i, (4,.1), (6,.6), (7,.3), (10,1)))
    return f
NW, ND = 14, 12
PIECES = {'kid-1': (N, lambda i: picture(0, kid1(i))), 'kid-2': (N, lambda i: picture(1, kid2(i), beside=kid1(i))), 'parent-1': (N, lambda i: picture(4, adult1(i), beside=adult2(i))), 'parent-2': (N, lambda i: picture(5, adult2(i))),
          'eye-left-to-right': (NE, glance(2)), 'eye-right-to-right': (NE, glance(3)),
          'wake-left': (NW, wake(2)), 'wake-right': (NW, wake(3)), 'doze-left': (ND, doze(2)), 'doze-right': (ND, doze(3))}
# One ha: up in a snap, then down. It has its own frame rate, so it's the same with --full. See the README.
LAUGHS = {f'laugh-{w}': (3, lambda i, k=k: picture(k, mood='laugh', ha=(1, .45, 0)[i])) for w, k in (('left', 2), ('right', 3))}
STILLS = {'octopus-asleep-left': lambda: picture(2, mood='asleep'), 'octopus-asleep-right': lambda: picture(3, mood='asleep'), 'parent-1': lambda: picture(4), 'parent-2': lambda: picture(5)}
ALBUM = {f'album-{k+1}': (lambda k=k: picture(k, look=None)) for k in range(6)}     # Only for --album, to check against fam.py's pictures

async def shoot(jobs):
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='chrome')
        async def worker(mine):
            g = await b.new_page(viewport=dict(width=1080, height=1920), device_scale_factor=.25)
            for path, f in mine:
                await g.set_content('<style>*{margin:0}svg{display:block}</style>'+f())
                im = Image.open(io.BytesIO(await g.screenshot())).convert('RGB').resize((135, 240), 3)
                os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)
        await asyncio.gather(*(worker(jobs[k::5]) for k in range(5)))
        await b.close()
if __name__ == '__main__':
    out, want = sys.argv[1], sys.argv[2:]
    test, album, rate = '--test' in want, '--album' in want, 2 if '--full' in want else 1; want = [w for w in want if w[:2] != '--']
    jobs = []
    for n, (count, f) in PIECES.items():
        if want and n not in want: continue
        for i in (range(0, count*rate, 4 if count > ND+2 else 1) if test else range(count*rate)): jobs.append((f'{out}/{n}/{i:03d}.png', lambda f=f, i=i: f(i/rate)))
    for n, (count, f) in LAUGHS.items():
        if not want or n in want: jobs += [(f'{out}-laughs/{n}/{i:03d}.png', lambda f=f, i=i: f(i)) for i in range(count)]
    if not want or 'stills' in want: jobs += [(f'{out}/stills/{n}.png', f) for n, f in STILLS.items()]
    if album: jobs += [(f'{out}/album/{n}.png', f) for n, f in ALBUM.items()]
    asyncio.run(shoot(jobs))
