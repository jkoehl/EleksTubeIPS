s=open('mugs3.py').read(); exec(s[:s.rindex('async def main')])
import os
N=28;TAU=2*math.pi
def S(t,k=1,p=0): return math.sin(TAU*(k*t+p))
def flame(x,y,w,h,t,p,cols=('#ff4a1a','#ff9a1f','#ffe45c')):
    o=''
    for i,c in enumerate(cols):
        q=1-.3*i;H=h*q*(1+.13*S(t,3,p+i*.13)+.08*S(t,5,p));W=w*q;b=w*.28*S(t,2,p+i*.1);b2=w*.2*S(t,4,p+.3)
        o+=f'<path d="M{x-W/2} {y}C{x-W*.75+b2} {y-H*.4} {x-W*.1+b} {y-H*.55} {x+b} {y-H}C{x+W*.12+b} {y-H*.6} {x+W*.8+b2} {y-H*.42} {x+W/2} {y}Q{x} {y+W*.28} {x-W/2} {y}z" fill="{c}"'+(f' {K}' if i==0 else '')+'/>'
    return o
def back(t):
    base=scene(0)
    i=base.index('<path d="M540 1000');j=base.index('<circle cx="540" cy="1000" r="560"')
    rays=base[i:j]
    rest=base[j:]
    a=rest.index('<path d="M-60 1420');b=rest.index('<g transform=""><path d="M-20')
    waves=''.join(f'<path d="M{-240+(k%2)*60+(120*t if k%2 else 120*(1-t))} {y+7*S(t,1,k*.2):.1f}'+'q30-24 60 0t60 0'*13+'" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="13"/>' for k,y in enumerate(range(1420,1700,70)))
    rest=rest[:a]+waves+rest[b:]
    r1=rest.replace('<circle cx="540" cy="1000" r="560"',f'<circle cx="540" cy="1000" r="{575+22*S(t):.0f}"')
    n=[0]
    def sw(m):
        n[0]+=1
        return f'<path transform="translate(40,640) rotate({float(m[1])+4*S(t,1,n[0]*.06):.2f})"'
    r1=re.sub(r'<path transform="translate\(40,640\) rotate\((-?\d+)\)"',sw,r1)
    return f'<rect width="1080" height="1920" fill="#ee3f86"/><g transform="rotate({20*t:.3f},540,1000)">{rays}</g>{r1}'
def torch2(x,t,p):
    return f'<circle cx="{x}" cy="900" r="{170+18*S(t,3,p):.0f}" fill="#ffd84a" opacity=".45"/><path d="M{x-17} 1060h34V1920h-34z" fill="#8a4a1a" {K}/>{flame(x,985,96,270,t,p)}<path d="M{x-62} 960H{x+62}L{x+36} 1110H{x-36}z" fill="#c9702c" {K}/><path d="M{x-52} 1010H{x+52}M{x-44} 1060H{x+44}" stroke="#ffd27a" stroke-width="13"/>'
def tiki(t):
    # two shouts and one blink per loop
    op=.5+.5*math.sin(TAU*(2*t)-math.pi/2); op=max(0,op)**.7
    bl=1 if not(.44<t<.56) else max(.08,abs(t-.5)/.06)
    look=26*S(t)
    m0=1235;mh=70+250*op
    brow=-34*op
    eyeS=lambda x:f'<g transform="translate({x},800) scale(1,{bl:.2f})"><circle r="92" fill="#fff6d8" {K}/><circle cx="{look:.1f}" cy="6" r="48" fill="#e23b2e"/><circle cx="{look:.1f}" cy="6" r="22" fill="#160a08"/><circle cx="{look-16:.1f}" cy="-14" r="13" fill="#fff"/></g>'
    mp=f'M290 {m0}Q540 {m0-60} 790 {m0}L750 {m0+mh:.0f}Q540 {m0+mh+60:.0f} 330 {m0+mh:.0f}z'
    mouth=f'<clipPath id="mo"><path d="{mp}"/></clipPath><path d="{mp}" fill="#4a0a12" stroke="#160a08" stroke-width="82" stroke-linejoin="round"/><path d="{mp}" fill="#4a0a12" stroke="#ffd84a" stroke-width="56" stroke-linejoin="round"/><g clip-path="url(#mo)"><ellipse cx="540" cy="{m0+mh+30:.0f}" rx="165" ry="{40+80*op:.0f}" fill="#ff5d73"/>'+''.join(f'<rect x="{x}" y="{m0-70}" width="88" height="{118+18*op:.0f}" rx="16" fill="#fff" stroke="#160a08" stroke-width="10"/>' for x in range(276,800,88))+f'</g><path d="{mp}" fill="none" {K}/>'
    m=(two('<path d="M200 830L60 870V1200L170 1260z" fill="#8a431a" '+K+'/><circle cx="118" cy="1035" r="42" fill="#17a38b" '+K+'/>')
     +body('M190 460H890L940 1120L870 1810H210L140 1120Z','#c96a2b')
     +rim(165,750,430,'#ffb25c')
     +two(f'<path transform="translate(0,{brow:.1f})" d="M225 610L500 700V775L205 690z" fill="#17a38b" {K}/>')
     +eyeS(365)+eyeS(715)
     +'<path d="M540 800L650 1090Q540 1150 430 1090z" fill="#e8944a" '+K+'/><path d="M485 1078h.1M595 1078h.1" stroke="#160a08" stroke-width="34" stroke-linecap="round"/>'
     +two('<path d="M205 1010L300 1050M200 1080L290 1110" stroke="#ffd84a" stroke-width="24" stroke-linecap="round"/>')+mouth)
    fl=flame(350,455,210,250,t,.2)+flame(730,455,210,250,t,.55)+flame(540,455,300,370,t,0)
    rot=3.2*S(t);sq=1+.022*S(t,2,.25)
    return f'<ellipse cx="540" cy="1812" rx="{360+14*S(t,2):.0f}" ry="34" opacity=".35"/><g transform="translate(540,1810) rotate({rot:.2f}) scale({.80/sq:.4f},{.80*sq:.4f}) translate(-540,-1810)">{fl}{m}</g>'
def embers(t):
    r=random.Random(9);o=''
    for i in range(16):
        x=r.randint(260,820);p=r.random();q=(t+p)%1;y=760-620*q
        o+=f'<circle cx="{x+40*S(q,1,p):.0f}" cy="{y:.0f}" r="{17*(1-q)+4:.1f}" fill="{r.choice(["#ffe45c","#fff4b0","#ffb52b"])}" opacity="{min(1,(1-q)*2):.2f}"/>'
    return o
defs=svg(0);defs=defs[:defs.index('</defs>')+7]
def frame(t): return defs+back(t)+f'<g transform="translate(0,-105)">{thatch()}</g>'+torch2(88,t,.1)+torch2(992,t,.6)+tiki(t)+embers(t)+'</svg>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920),device_scale_factor=.5)
        for i in range(N):
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+frame(i/N));await g.screenshot(path=f'fr/{i:03d}.png')
        await b.close()
asyncio.run(main())
