import math,random,asyncio
from playwright.async_api import async_playwright
L,R,T,M,B=270,810,520,925,1330; C=540
D={0:[(L,T,L,B),(R,T,R,B),(L,T,R,T),(L,B,R,B)],
1:[(345,680,C,T),(C,T,C,B),(340,B,740,B)],
2:[(R,T,R,M-40),(R,M-40,L,B),(L,T,R,T),(L,B,R,B)],
3:[(R,T,R,B),(L,T,R,T),(L+110,M,R,M),(L,B,R,B)],
4:[(L,T,L,M+60),(R-70,T,R-70,B+40),(L,M+60,R+40,M+60)],
5:[(L,T,L,M),(R,M,R,B),(L,T,R,T),(L,M,R,M),(L,B,R,B)],
6:[(L,T,L,B),(R,M,R,B),(L,T,R,T),(L,M,R,M),(L,B,R,B)],
7:[(R,T,450,B+40),(L,T,R,T)],
8:[(L,T,L,B),(R,T,R,B),(L,T,R,T),(L,M,R,M),(L,B,R,B)],
9:[(L,T,L,M),(R,T,R,B),(L,T,R,T),(L,M,R,M),(L,B,R,B)]}
W=128
def pole(x1,y1,x2,y2):
    n=math.hypot(x2-x1,y2-y1);a=math.degrees(math.atan2(y2-y1,x2-x1));e=58
    s=f'<g transform="translate({x1},{y1}) rotate({a})"><rect x="{-e}" y="{-W/2}" width="{n+2*e}" height="{W}" rx="26" fill="url(#bam)" stroke="#3a1a05" stroke-width="9"/>'
    k=max(2,round((n+2*e)/200))
    for i in range(1,k):
        x=-e+(n+2*e)*i/k
        s+=f'<rect x="{x-13}" y="{-W/2-7}" width="26" height="{W+14}" rx="12" fill="url(#node)" stroke="#6b3509" stroke-width="5"/>'
    return s+'</g>'
def lash(x,y):
    s=f'<g transform="translate({x},{y})">'
    for r in (45,-45):
        s+=f'<g transform="rotate({r})">'
        for i in(-1,0,1): s+=f'<rect x="-80" y="{i*25-12}" width="160" height="24" rx="12" fill="#b5492a" stroke="#4a1408" stroke-width="5"/>'
        s+='</g>'
    return s+'</g>'
def digit(d):
    seg=D[d];pts={}
    for a in seg:
        for p in((a[0],a[1]),(a[2],a[3])): pts[p]=pts.get(p,0)+1
    j=[p for p,c in pts.items() if c>1]
    if d in(3,9,8,6,5): j+=[(x,M) for x in(L,R) if (x,M) not in j and any(a[0]==a[2]==x and a[1]<M<a[3] for a in seg)]
    if d==1:j.append((C,B))
    if d==4:j+=[(R-70,M+60)]
    sil=''.join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{e}"/>' for a,b,c,e in seg)
    return (f'<g stroke="#ff9a2e" stroke-width="210" stroke-linecap="round" filter="url(#blur)" opacity=".6">{sil}</g>'
     f'<g stroke="#0b0a14" stroke-width="172" stroke-linecap="round" opacity=".9">{sil}</g>'
     +''.join(pole(*a) for a in seg)+''.join(lash(*p) for p in j))
def torch(x):
    return f'''<circle cx="{x}" cy="640" r="230" fill="url(#fl)"/><rect x="{x-17}" y="760" width="34" height="840" fill="#7a4313" stroke="#2a1204" stroke-width="6"/>
<path d="M{x-46} 690h92l-24 120h-44z" fill="#a8641f" stroke="#2a1204" stroke-width="7"/>
<path d="M{x} 470c70 100 62 150 46 220h-92c-26-80 20-110 46-220z" fill="#ff7a18"/><path d="M{x} 570c34 50 30 85 20 120h-40c-12-40 8-60 20-120z" fill="#ffe27a"/>'''
def leaf(x,y,a,s,c):
    p='';
    for i in range(9):
        t=i/9;X=60+t*420;l=190*(1-t*.75);
        for q in(1,-1): p+=f'<path d="M{X} 0Q{X+l*.5} {q*l*.35} {X+l*.75} {q*l}Q{X+l*.1} {q*l*.6} {X-26} 0z"/>'
    return f'<g transform="translate({x},{y}) rotate({a}) scale({s})" fill="{c}"><rect y="-7" width="520" height="14" rx="7"/>{p}</g>'
def thatch():
    r=random.Random(4);s='<rect width="1080" height="215" fill="#5d3410"/>'
    for row,(y,c) in enumerate([(300,['#8a5419','#744412']),(205,['#b07428','#96601d']),(105,['#d19a40','#b98030'])]):
        for i in range(-1,37):
            x=i*30+row*9;s+=f'<path d="M{x} {y-170}h36l{r.randint(-9,4)} {150+r.randint(0,60)}l-18 22z" fill="{r.choice(c)}"/>'
    return s
def lights():
    s='<path d="M0 330Q270 470 540 370T1080 330" fill="none" stroke="#1a0d08" stroke-width="8"/>'
    for x,y,c in[(130,382,'#ff4f6d'),(330,408,'#ffd23f'),(540,372,'#2fe0c0'),(750,352,'#ff8a2a'),(950,354,'#ff4f6d')]:
        s+=f'<circle cx="{x}" cy="{y+26}" r="62" fill="{c}" opacity=".28"/><circle cx="{x}" cy="{y+26}" r="27" fill="{c}"/><circle cx="{x-8}" cy="{y+18}" r="9" fill="#fff" opacity=".8"/>'
    return s
O='stroke="#1c0d08" stroke-width="10" stroke-linejoin="round"'
def flower(x,y,s,c='#ff3f74'):
    return f'<g transform="translate({x},{y}) scale({s})">'+''.join(f'<path transform="rotate({i*72})" d="M0 0C-75-50-62-140 0-135C62-140 75-50 0 0z" fill="{c}" stroke="#5e0a28" stroke-width="8"/>' for i in range(5))+'<circle r="26" fill="#a80f43"/><path d="M0 0L52-62" stroke="#ffd23f" stroke-width="15" stroke-linecap="round"/></g>'
def mug(c,h):
    return f'''<path d="M600 1490L668 1370" stroke="#ff4f6d" stroke-width="20" stroke-linecap="round"/>{flower(455,1500,.55)}
<path d="M415 1510h250l-22 330h-206z" fill="{c}" {O}/><rect x="402" y="1490" width="276" height="46" rx="20" fill="{h}" {O}/>
<path d="M440 1592l84 26v-20zM640 1592l-84 26v-20z" fill="#1c0d08" stroke="#1c0d08" stroke-width="12"/><ellipse cx="488" cy="1648" rx="27" ry="21" fill="#fff3c4" {O}/><ellipse cx="592" cy="1648" rx="27" ry="21" fill="#fff3c4" {O}/>
<path d="M526 1640h28l18 62h-64z" fill="{h}" {O}/><rect x="462" y="1732" width="156" height="62" rx="16" fill="#fff3c4" {O}/><path d="M501 1732v62M540 1732v62M579 1732v62" stroke="#1c0d08" stroke-width="9"/>'''
def pine():
    s=''.join(f'<path transform="translate(540,1590) rotate({a})" d="M-30 0Q-34-120 0-{l}Q34-120 30 0z" fill="{c}" {O}/>' for a,l,c in[(-58,165,'#157a4e'),(58,165,'#157a4e'),(-30,200,'#1d9a60'),(30,200,'#1d9a60'),(0,225,'#2fbf78')])
    return s+f'<defs><clipPath id="pc"><ellipse cx="540" cy="1710" rx="118" ry="142"/></clipPath></defs><ellipse cx="540" cy="1710" rx="118" ry="142" fill="#ffb52b" {O}/><g clip-path="url(#pc)" stroke="#b8620c" stroke-width="10">'+''.join(f'<path d="M{x} 1500l400 400M{x+400} 1500l-400 400"/>' for x in range(140,760,62))+f'</g><ellipse cx="540" cy="1710" rx="118" ry="142" fill="none" {O}/>'
def coco():
    return f'''<path d="M610 1640L680 1450" stroke="#2fe0c0" stroke-width="22" stroke-linecap="round"/><path d="M470 1640L415 1470" stroke="#e8c98a" stroke-width="12"/>
<path d="M285 1500Q410 1350 545 1455Z" fill="#ff4f6d" {O}/><path d="M285 1500Q345 1420 400 1408L415 1478zM470 1410Q515 1425 545 1455L415 1478z" fill="#ffd23f" opacity=".9"/>
<path d="M385 1650a155 170 0 0 0 310 0z" fill="#7b4420" {O}/><ellipse cx="540" cy="1650" rx="155" ry="42" fill="#fff6e2" {O}/><ellipse cx="540" cy="1652" rx="118" ry="24" fill="#7fe8d8"/>
<path d="M430 1740q20 40 55 62M600 1790q40-20 55-60" stroke="#b97a45" stroke-width="10" fill="none" stroke-linecap="round"/>{flower(655,1640,.5,'#ffd23f')}'''
def hib(): return leaf(540,1700,155,.5,'#1d9a60')+leaf(540,1700,25,.5,'#1d9a60')+flower(540,1690,1.15)
mot=[mug('#17a38b','#6fe3c6'),pine(),hib(),coco(),mug('#e0672b','#ffb25c')]
def svg(d):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#07192e"/><stop offset=".45" stop-color="#1b1743"/><stop offset=".78" stop-color="#5b1748"/><stop offset="1" stop-color="#7d2436"/></linearGradient>
<linearGradient id="bam" x2="0" y2="1"><stop stop-color="#c98a2b"/><stop offset=".28" stop-color="#fff0a8"/><stop offset=".6" stop-color="#f3c04e"/><stop offset="1" stop-color="#a8641a"/></linearGradient>
<linearGradient id="node" x2="0" y2="1"><stop stop-color="#b87722"/><stop offset=".3" stop-color="#ffe48c"/><stop offset="1" stop-color="#8f5012"/></linearGradient>
<radialGradient id="fl"><stop stop-color="#ff9a2e" stop-opacity=".75"/><stop offset="1" stop-color="#ff7a18" stop-opacity="0"/></radialGradient>
<linearGradient id="wood" x2="0" y2="1"><stop stop-color="#9a5422"/><stop offset="1" stop-color="#4a210b"/></linearGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="48"/></filter></defs>
<rect width="1080" height="1920" fill="url(#sky)"/>
{leaf(-40,1330,-62,1.05,'#0d4a4a')}{leaf(1120,1330,242,1.05,'#0d4a4a')}{leaf(-60,1420,-25,.8,'#0a3a40')}{leaf(1140,1420,205,.8,'#0a3a40')}
{torch(75)}{torch(1005)}
<rect y="1760" width="1080" height="160" fill="url(#wood)"/><rect y="1748" width="1080" height="26" fill="#d08a3c"/><path d="M0 1830H1080M0 1885H1080" stroke="#35160a" stroke-width="7"/>
{thatch()}{lights()}{digit(d)}{mot[d%5]}</svg>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920))
        for d in range(10):
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+svg(d));await g.screenshot(path=f'out/tiki-{d}.png')
        await b.close()
asyncio.run(main())
