s=open('anim.py').read(); exec(s[:s.rindex('async def main')])
import itertools
from PIL import Image
NF=76; PITCH=2432; STEP=10
def uniq(w):
    c=itertools.count();cur={k:k for k in('b','mo','pc','om')};out=''
    for q in re.split(r'(<clipPath id="(?:b|mo|pc)">|<linearGradient id="om")',w):
        m=re.fullmatch(r'<clipPath id="(b|mo|pc)">|<linearGradient id="(om)"',q)
        if m: k=m[1] or m[2];cur[k]=f'{k}{next(c)}';out+=q.replace(f'id="{k}"',f'id="{cur[k]}"')
        else: out+=re.sub(r'url\(#(b|mo|pc|om)\)',lambda z:f'url(#{cur[z[1]]})',q)
    return out
def shoes(t,p,c,w=150):
    o=''
    for sgn in(-1,1):
        a=S(t,STEP,p+(0 if sgn<0 else .5));lift=max(0,a)*70;fw=S(t,STEP,p+(0 if sgn<0 else .5)-.25)*46
        x=540+sgn*w+fw;y=1830-lift
        o+=f'<path d="M{540+sgn*w} 1720L{x:.0f} {y-22:.0f}" stroke="#160a08" stroke-width="92" stroke-linecap="round"/><path d="M{540+sgn*w} 1720L{x:.0f} {y-22:.0f}" stroke="{c}" stroke-width="64" stroke-linecap="round"/><path d="M{x-66:.0f} {y+22:.0f}Q{x-76:.0f} {y-52:.0f} {x+8:.0f} {y-52:.0f}Q{x+112:.0f} {y-40:.0f} {x+116:.0f} {y+22:.0f}z" fill="{c}" {K}/>'
    return o
def walk(g,feet,t,p,x,sc):
    bob=-34*abs(S(t,STEP,p));rot=4.2*S(t,STEP,p+.12);sq=1+.025*S(t,2*STEP,2*p+.1)
    return f'<g transform="translate({x:.1f},1752) scale({sc}) translate(-540,-1852)"><ellipse cx="540" cy="1852" rx="330" ry="26" opacity=".32"/>{feet}<g transform="translate(0,{bob-46:.1f}) translate(540,1810) rotate({rot:.2f}) scale({1/sq:.4f},{sq:.4f}) translate(-540,-1810)">{g}</g></g>'
def maraca(x,y,a,c): return f'<g transform="translate({x},{y}) rotate({a:.1f})"><path d="M0 0V-150" stroke="#160a08" stroke-width="46" stroke-linecap="round"/><path d="M0 0V-150" stroke="#8a4a1a" stroke-width="24" stroke-linecap="round"/><ellipse cy="-215" rx="78" ry="96" fill="{c}" {K}/><path d="M-70 -235Q0 -205 70 -235M-74 -195Q0 -165 74 -195" stroke="#ffe45c" stroke-width="18" fill="none"/></g>'
def hip(t):
    g=G[6];return f'{g[1]}{g[2]}<g transform="translate(-108,{-770+8*S(t,2*STEP):.1f}) scale(1.2)">{coco()}</g>{POST[6]}'
def pin(t):
    a1,a2=24*S(t,2*STEP),24*S(t,2*STEP,.5)
    arm=lambda d:f'<path d="{d}" fill="none" stroke="#160a08" stroke-width="86" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#ffb21f" stroke-width="58" stroke-linecap="round"/>'
    g=(0,G[5][1],G[5][2].replace('M420 1715Q540 1790 660 1715','M400 900Q540 1040 680 900'))
    leaf_=re.sub(r'rotate\((-?\d+)\)',lambda m:f'rotate({int(m[1])+4*S(t,STEP,int(m[1])*.004):.1f})',g[1])
    return arm('M200 1230Q90 1240 70 1110')+arm('M880 1230Q990 1240 1010 1110')+maraca(70,1110,-14+a1,'#e23b6a')+maraca(1010,1110,14+a2,'#17a38b')+leaf_+g[2]+f'<circle cx="70" cy="1110" r="52" fill="#ffb21f" {K}/><circle cx="1010" cy="1110" r="52" fill="#ffb21f" {K}/>'
def frame(i):
    t=i/NF
    ch=[(hip(t),shoes(t,0,'#8474e0'),0,.70,0),(tiki((3*t)%1),shoes(t,.33,'#8a431a',130),.33,.80,-811),(pin(t),shoes(t,.66,'#e0862a',130),.66,.66,-1622)]
    o=''
    for g,f,p,sc,off in ch:
        x=(540+off+i*PITCH/NF)%PITCH
        for X in(x,x-PITCH):
            if -520<X<1600: o+=walk(g,f,t,p,X,sc)
    base=scene(0);a=base.index('<path d="M-60 1420');b=base.index('<g transform=""><path d="M-20')
    wv=''.join(f'<path d="M{-240+(k%2)*60+120*((4*t)%1):.1f} {y}'+'q30-24 60 0t60 0'*13+'" fill="none" stroke="#fff" stroke-opacity=".65" stroke-width="12"/>' for k,y in enumerate(range(1420,1700,62)))
    return defs+base[:a]+wv+base[b:]+uniq(o)+f'<g transform="translate(0,-105)">{thatch()}</g></svg>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920),device_scale_factor=.5)
        for i in range(NF):
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+frame(i));await g.screenshot(path=f'pf/{i:03d}.png')
        await b.close()
asyncio.run(main())
import os
os.makedirs('pv',exist_ok=True)
# mock-up of the clock: six identical screens at the measured spacing
for i in range(NF):
    im=Image.open(f'pf/{i:03d}.png').convert('RGB').resize((135,240),3);o=Image.new('RGB',(5*304+135+60,290),'#0e0c14')
    for k in range(6): o.paste(im,(30+k*304,25))
    o.save(f'pv/{i:03d}.png')
