s=open('anim.py').read(); exec(s[:s.rindex('async def main')])
P0=2160; CX=5940
def spline(pts,n=26):
    p=[pts[0]]+pts+[pts[-1]];o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(tuple(.5*((2*b[j])+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    return o+[pts[-1]]
def tent(pts,w0,w1,side=1,suck=True):
    q=spline(pts);n=len(q)-1
    w=lambda i:w0+(w1-w0)*(i/n)
    def seg(c,e=0,f=1,off=0,op=1):
        r=f'<g stroke="{c}" stroke-linecap="round" opacity="{op}">'
        for i in range(n):
            (x,y),(u,v)=q[i],q[i+1];L=math.hypot(u-x,v-y) or 1;nx,ny=-(v-y)/L*side,(u-x)/L*side;k=w(i)*off
            r+=f'<path d="M{x+nx*k:.1f} {y+ny*k:.1f}L{u+nx*k:.1f} {v+ny*k:.1f}" stroke-width="{w(i)*f+e:.1f}"/>'
        return r+'</g>'
    o=seg('#160a08',28)+seg('#5a1fa8')+seg('#9a45e6',0,.72,-.13)+seg('#d79bff',0,.10,-.32,.9)
    if suck:
        acc=0;last=None
        for i in range(n):
            (x,y),(u,v)=q[i],q[i+1];L=math.hypot(u-x,v-y);acc+=L
            if last is None or acc-last>w(i)*.52:
                last=acc;L=L or 1;nx,ny=-(v-y)/L*side,(u-x)/L*side;k=w(i)*.29;r=w(i)*.17
                o+=f'<circle cx="{x+nx*k:.0f}" cy="{y+ny*k:.0f}" r="{r:.0f}" fill="#ffc4ea" stroke="#3a1070" stroke-width="{max(5,r*.22):.0f}"/><circle cx="{x+nx*k:.0f}" cy="{y+ny*k:.0f}" r="{r*.42:.0f}" fill="#d0609c"/>'
    return o
def at(i,g): return f'<g transform="translate({i*P0},0)">{g}</g>'
def mir(g): return f'<g transform="translate({2*CX},0) scale(-1,1)">{g}</g>'
def W(i,*p): return [(i*P0+x,y) for x,y in p]
def maitai():
    ice=''.join(f'<rect transform="translate({x},{y}) rotate({r})" x="-62" y="-62" width="124" height="124" rx="20" fill="#fff" opacity=".6" stroke="#fff" stroke-width="8"/>' for x,y,r in[(360,650,12),(520,610,-14),(690,660,20),(440,770,-20),(620,790,8)])
    lime='<g transform="translate(300,520)"><circle r="135" fill="#2f9a3e" '+K+'/><circle r="108" fill="#e9ffc0"/>'+''.join(f'<path transform="rotate({a})" d="M0-12L38-92Q0-112-38-92z" fill="#8fdc4a"/>' for a in range(0,360,60))+'</g>'
    return straw(690,'#2fe0c0',12)+umb(560,270,1.15)+f'''<g transform="translate(790,560) scale(1.15)">{mint(0,0)}</g><path d="M215 540H865L790 1240Q540 1290 290 1240z" fill="#fff" opacity=".35"/>
<clipPath id="gl"><path d="M225 590H855L785 1225Q540 1270 295 1225z"/></clipPath><linearGradient id="mt" x2="0" y2="1"><stop stop-color="#8a2a10"/><stop offset=".3" stop-color="#f0701a"/><stop offset="1" stop-color="#ffc93a"/></linearGradient>
<g clip-path="url(#gl)"><rect x="200" y="590" width="700" height="700" fill="url(#mt)"/>{ice}</g><path d="M215 540H865L790 1240Q540 1290 290 1240z" fill="none" {K}/><path d="M285 640L345 1150" stroke="#fff" stroke-width="26" stroke-linecap="round" opacity=".75"/>{lime}{flower(545,520,.75)}'''
def pinedrink(): return f'<g transform="translate(-378,-1890) scale(1.7)">{pine()}</g>'+f'<g transform="translate(0,-10)">{umb(300,330,1.1)}{straw(770,"#ff4f6d",16)}</g>'+flower(790,860,.8)
def hippo():
    g=G[6];return f'<g transform="translate(540,1640) scale(.78) translate(-540,-1810)">{g[1]}{g[2]}<g transform="translate(-108,-770) scale(1.2)">{coco()}</g>{POST[6]}</g>'
def scared(): return f'<g transform="translate(0,-170)">{tiki(.0001+.25)}</g>'
def head():
    p='M4480 1900C4180 1400 4230 330 5300 175Q5940 90 6580 175C7650 330 7700 1400 7400 1900z'
    spots=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.8}" fill="#c884ff"/>' for x,y,r in[(4620,720,40),(4760,520,58),(4900,400,34),(5330,1250,44),(5230,1160,24),(4520,1010,28)])
    eye1=f'''<ellipse cx="4960" cy="880" rx="312" ry="322" fill="#3d1080"/><circle cx="4960" cy="880" r="275" fill="#fff8d8" {K}/><circle cx="5010" cy="900" r="185" fill="#ffb51f" stroke="#e2561a" stroke-width="26"/>{''.join(f'<path transform="translate(5010,900) rotate({a})" d="M0-105V-160" stroke="#e2561a" stroke-width="13"/>' for a in range(0,360,24))}<rect x="4895" y="845" width="230" height="110" rx="52" fill="#160a08"/><circle cx="4925" cy="800" r="50" fill="#fff"/><circle cx="5080" cy="985" r="24" fill="#fff" opacity=".85"/>
<path d="M4640 800Q4720 540 5010 560Q5260 600 5290 830Q5000 640 4640 800z" fill="#7a2cc8" {K}/><path d="M4600 690Q4800 480 5330 690" fill="none" stroke="#160a08" stroke-width="58" stroke-linecap="round"/>'''
    mouth='M4640 1290Q5290 1560 5940 1560Q6590 1560 7240 1290Q6900 1790 5940 1800Q4980 1790 4640 1290z'
    teeth=''.join(f'<path d="M{x} {1290+max(0,270-((5940-x)/1300)**2*270)-20:.0f}h150l-75 150z" fill="#fff" stroke="#160a08" stroke-width="12" stroke-linejoin="round"/>' for x in range(4760,7100,172))
    lei=''
    for k in range(-9,10):
        x=5940+k*158;y=395+ (k/9)**2*250
        lei+=f'<g transform="translate({x},{y:.0f}) rotate({k*9})">{flower(0,0,.72,["#ff3f74","#ffd23f","#ff8a2a"][k%3])}</g>'
    return f'''<clipPath id="hd"><path d="{p}"/></clipPath><linearGradient id="hg" x2="0" y2="1"><stop stop-color="#b45cff"/><stop offset=".55" stop-color="#8d35d6"/><stop offset="1" stop-color="#1f86a8"/></linearGradient><path d="{p}" fill="url(#hg)"/><g clip-path="url(#hd)">{spots}{mir(spots)}<path d="{p}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="22" transform="translate(30,26)"/><path d="{p}" fill="none" stroke="#3a1070" stroke-opacity=".5" stroke-width="90" transform="translate(-20,0)"/></g><path d="{p}" fill="none" {K}/>
<path d="{mouth}" fill="#4a0a2a" {K}/><clipPath id="mm"><path d="{mouth}"/></clipPath><g clip-path="url(#mm)"><ellipse cx="5940" cy="1800" rx="900" ry="150" fill="#ff5d9a"/>{teeth}</g><path d="{mouth}" fill="none" {K}/>{eye1}<g transform="translate({2*CX},0) scale(-1,1)">{eye1}</g>{lei}'''
def armA(): return tent(W(2,(500,1650),(100,1560))+W(1,(1500,1640),(1010,1420),(620,1120),(230,1040),(110,800),(200,570),(345,590),(370,710),(280,750)),330,58,-1)
def armB(): return tent(W(2,(600,1800),(0,1700))+W(1,(1400,1560),(1000,1660),(400,1590))+W(0,(1700,1500),(1080,1590),(620,1590),(210,1500),(70,1260),(260,1060),(800,1000),(975,780),(940,540),(800,430),(690,500),(740,610)),290,58,1)
def armBback(): return armB()
def armBfront(): return '<clipPath id="fr"><path d="M-400 1370H6000V1920H-400z"/></clipPath><g clip-path="url(#fr)">'+armB()+'</g>'
def drape(): return tent([(5330,1690),(5080,1640),(4830,1700),(4680,1830),(4520,1810),(4490,1700),(4590,1690)],200,55,1)
def world():
    rays=''
    for i in range(0,60,2):
        t,u=math.radians(i*6),math.radians(i*6+6)
        rays+=f'<path d="M{CX} 1000L{CX+9000*math.cos(t):.0f} {1000+9000*math.sin(t):.0f}L{CX+9000*math.cos(u):.0f} {1000+9000*math.sin(u):.0f}z" fill="#ff6d92"/>'
    waves=''.join(f'<path d="M{-60+(k%2)*60} {y}'+'q30-24 60 0t60 0'*101+'" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="12"/>' for k,y in enumerate(range(1420,1730,70)))
    bam=''.join(f'<rect x="{x}" y="1765" width="104" height="170" rx="16" fill="url(#bam2)" stroke="#5a2a08" stroke-width="8"/><rect x="{x-3}" y="1850" width="110" height="18" rx="9" fill="#a8641a" stroke="#5a2a08" stroke-width="5"/>' for x in range(0,11880,108))
    pal=palm(0)+at(5,palm(1))
    return f'''<rect width="11880" height="1920" fill="#ee3f86"/>{rays}<circle cx="{CX}" cy="1000" r="4000" fill="#ffd84a" opacity=".35"/><circle cx="{CX}" cy="1000" r="3500" fill="#ffd84a"/><rect y="1370" width="11880" height="550" fill="#0fb0b8"/>{waves}{pal}
{armBback()}{mir(armBback())}{at(0,scared())}{at(5,hippo())}
{at(1,maitai())}{at(4,pinedrink())}
{armBfront()}{mir(armBfront())}{armA()}{mir(armA())}{head()}
{bam}<rect x="-10" y="1735" width="11900" height="62" fill="#c9702c" stroke="#5a2a08" stroke-width="9"/><path d="M0 1752H11880" stroke="#ffb868" stroke-width="9"/>{drape()}{mir(drape())}
{''.join(at(i,'<g transform="translate(0,-105)">'+thatch()+'</g>') for i in range(6))}'''
w=world()
# elements reuse ids per panel: make clip ids unique
import itertools
c=itertools.count()
parts=re.split(r'(<clipPath id="(?:b|mo|pc)">|<linearGradient id="om")',w);cur={'b':'b','mo':'mo','pc':'pc','om':'om'};out=''
for q in parts:
    m=re.fullmatch(r'<clipPath id="(b|mo|pc)">|<linearGradient id="(om)"',q)
    if m:
        k=m[1] or m[2];cur[k]=f'{k}{next(c)}';out+=q.replace(f'id="{k}"',f'id="{cur[k]}"')
    else: out+=re.sub(r'url\(#(b|mo|pc|om)\)',lambda z:f'url(#{cur[z[1]]})',q)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920))
        for i in range(6):
            d=defs.replace('viewBox="0 0 1080 1920"',f'viewBox="{i*P0} 0 1080 1920"')
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+d+out+'</svg>');await g.screenshot(path=f'album/octopus-{i+1}.png')
        await b.close()
asyncio.run(main())
from PIL import Image
o=Image.new('RGB',(6*270+5*90+60,540+300),'#15121c')
for i in range(6):
    im=Image.open(f'album/octopus-{i+1}.png').convert('RGB');o.paste(im.resize((270,480),3),(30+i*360,30));o.paste(im.resize((135,240),3),(200+i*270,560))
o.save('check3.png');o.crop((0,0,o.width,540)).save('octopus-preview.png')
