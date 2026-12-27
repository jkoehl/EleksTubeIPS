s=open('anim.py').read(); exec(s[:s.rindex('async def main')])
import sys
NF=66
def sm(a,b,x): x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
base=scene(0)
ip=base.index('<g transform=""><path d="M-20');ib=base.index('<rect x="-20" y="1765"');iw=base.index('<path d="M-60 1420')
SKY,PALMS,BAR=base[:iw],base[ip:ib],base[ib:]
V='M10 1530Q310 1340 420 812Q470 780 540 800Q610 780 660 812Q770 1340 1070 1530z'
ST=[('M500 805C490 950 430 1050 440 1180S330 1400 290 1545',58,0),('M555 805C585 980 535 1080 570 1230S555 1430 600 1560',76,.02),('M615 808C640 960 705 1060 690 1180S800 1400 850 1540',54,.05),('M442 1165C400 1250 220 1340 150 1500',36,.15)]
rr=random.Random(21)
ROCK=[(.36+.37*rr.random(),rr.uniform(-1,1),rr.uniform(.65,1.12),rr.uniform(11,30)) for _ in range(120)]
PUFF=[(rr.random(),rr.uniform(-1,1),rr.uniform(.7,1.25)) for _ in range(20)]
def mix(a,b,q): return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-q)+int(b[i:i+2],16)*q):02x}' for i in(1,3,5))
def vol(t):
    E=sm(.35,.42,t)*(1-sm(.76,.88,t)); R=sm(.18,.33,t)*(1-sm(.37,.44,t)); D=sm(.24,.42,t)*(1-sm(.80,.98,t)); C=sm(.80,.99,t)
    heat=max(.25+.12*S(t,5),R,E)
    sh=9*R+7*E;dx,dy=sh*math.sin(97*t*TAU),sh*.7*math.sin(71*t*TAU+1)
    waves=''.join(f'<path d="M{-240+(k%2)*60+(120*((2*t)%1) if k%2 else 120*(1-(2*t)%1)):.1f} {y}'+'q30-24 60 0t60 0'*13+f'" fill="none" stroke="{mix("#ffffff","#ffb060",D*.8)}" stroke-opacity=".7" stroke-width="13"/>' for k,y in enumerate([1420,1490,1590,1650,1705]))
    o=SKY+waves+f'<rect width="1080" height="1920" fill="#2a0a3c" opacity="{.58*D:.3f}"/>'
    o+=f'<radialGradient id="gw"><stop stop-color="#ffb030" stop-opacity=".95"/><stop offset="1" stop-color="#ff4a1a" stop-opacity="0"/></radialGradient><circle cx="540" cy="700" r="{260+520*max(R*.5,E):.0f}" fill="url(#gw)" opacity="{.25+.65*max(R*.7,E):.2f}"/>'
    g=''
    # smoke: thin wisps to a dark ash plume
    big=max(E,.45*R);col=mix('#f3dcea','#4a2f55',max(D*.95,R*.6));edge=mix('#c99ab8','#1f1028',D)
    for i,(p,x,z) in enumerate(PUFF):
        q=(5*t+p)%1
        if i>=8 and big<.12: continue
        a=(1 if i<8 else big);r=z*(24+70*q)*(1+1.25*big)*(a**.5)
        px=540+x*(30+q*(70+330*big))+30*S(q,1,p);py=790-q*(430+120*big)
        op=min(1,q*7)*(1-sm(.68,1,q))*(.75+.25*D)
        g+=f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{r:.0f}" fill="{col}" stroke="{edge}" stroke-width="9" opacity="{op:.2f}"/>'
    for a,b,p in((.485,.505,'M300 230L380 380L320 390L420 560'),(.61,.63,'M800 220L720 370L785 385L690 550')):
        if a<=t<=b: g+=f'<path d="{p}" fill="none" stroke="#fff6b0" stroke-width="26" stroke-linejoin="round"/><path d="{p}" fill="none" stroke="#fff" stroke-width="12"/>'
    # fountain behind the rim
    if E>.02:
        tt=(5*t)%1
        g+=flame(455,840,150*E,360*E,tt,.3)+flame(625,840,150*E,350*E,tt,.7)+flame(540,850,250*E+20,610*E,tt,0)
    elif R>.15:
        tt=(6*t)%1;g+=flame(540,835,120*R,150*R,tt,.1)
    rock=mix('#6a3a4a','#3a1c30',D)
    g+=f'<clipPath id="vc"><path d="{V}"/></clipPath><path d="{V}" fill="{rock}"/><g clip-path="url(#vc)"><path d="M420 800Q330 1300 10 1530H420Q480 1200 470 800z" fill="#fff" opacity=".12"/><path d="M660 800Q770 1340 1070 1530H700Q640 1200 620 800z" fill="#000" opacity=".25"/><path d="M380 1010l40 60-30 80M690 990l-34 70 40 70M250 1330l60 30M800 1310l-50 50M480 1330l30 70M650 1370l-20 70" fill="none" stroke="#1c0c1a" stroke-width="15" stroke-linecap="round"/>'
    ck=max(R,E)
    g+=f'<g opacity="{ck:.2f}" fill="none" stroke-linejoin="round" stroke-linecap="round"><path id="k" d="M400 940L450 1010 430 1090 480 1160M690 960L640 1040 665 1110 620 1200M330 1200L380 1270M770 1220L720 1290" stroke="#ff5a1a" stroke-width="22"/><path d="M400 940L450 1010 430 1090 480 1160M690 960L640 1040 665 1110 620 1200M330 1200L380 1270M770 1220L720 1290" stroke="#ffe45c" stroke-width="8"/></g></g>'
    g+=f'<path d="{V}" fill="none" {K}/><path d="M-20 1545Q60 1470 170 1505Q260 1455 350 1520Q450 1485 540 1530Q650 1480 740 1520Q840 1455 930 1508Q1030 1470 1100 1545z" fill="{mix("#1d9a60","#0f5a4a",D)}" {K}/>'
    # lava rivers
    for p,w,dl in ST:
        f=sm(.38+dl,.62+dl,t)
        if f<.015 or C>.985: continue
        def ln(c,ww,ex=''): return f'<path d="{p}" pathLength="1" fill="none" stroke="{c}" stroke-width="{ww:.1f}" stroke-linecap="round" stroke-dasharray="{f:.3f} 3" {ex}/>'
        W=w*(.95+.4*f)
        g+=f'<g opacity="{1-sm(.45,1,C):.2f}">'+ln('#160a08',W+26)+ln(mix('#ff3d12','#5a1a20',C),W)+ln(mix('#ff8a1f','#7a2418',C),W*.62)+ln(mix('#ffe45c','#a8381a',C),W*.26)
        if C<.4:
            for m in range(7):
                u=(m/7+4*t)%1
                if u<f-.04: g+=f'<path d="{p}" pathLength="1" fill="none" stroke="#fff3a8" stroke-width="{w*.2:.1f}" stroke-linecap="round" stroke-dasharray="0 {u:.3f} .035 5"/>'
        g+='</g>'
    # crater lip with glowing pool
    g+=f'<ellipse cx="540" cy="812" rx="122" ry="30" fill="{mix("#5a1a20","#ff7a1a",heat)}" {K}/><ellipse cx="540" cy="816" rx="{84+18*heat:.0f}" ry="17" fill="{mix("#c23a1a","#ffe45c",heat)}"/>'
    if E>.02: g+=f'<ellipse cx="540" cy="800" rx="{100*E:.0f}" ry="{58*E:.0f}" fill="#ffe45c"/><ellipse cx="540" cy="796" rx="{62*E:.0f}" ry="{40*E:.0f}" fill="#fffbd0"/>'
    # lava bombs
    for t0,vx,vy,r in ROCK:
        q=(t-t0)/.17
        if 0<=q<=1:
            f=lambda q:(540+vx*430*q,790-vy*1880*q+(1500+500*abs(vx))*q*q)
            x,y=f(q);x2,y2=f(max(0,q-.07))
            if y>1560: continue
            c=mix('#fff0a0','#ff4a1a',min(1,q*1.3))
            g+=f'<path d="M{x2:.0f} {y2:.0f}L{x:.0f} {y:.0f}" stroke="#ff8a1f" stroke-width="{r*1.1:.0f}" stroke-linecap="round" opacity=".7"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{c}" stroke="#7a1a10" stroke-width="6"/>'
    # steam where lava meets sea
    for (x,y),st in(((290,1550),.60),((600,1565),.62),((850,1545),.65)):
        a=sm(st,st+.06,t)*(1-sm(.82,.95,t))
        if a>.03:
            g+=f'<ellipse cx="{x}" cy="{y+14}" rx="{95*a:.0f}" ry="24" fill="#ffd23f"/>'
            for m in range(5):
                q=(m/5+6*t+x*.01)%1
                g+=f'<circle cx="{x+(m-2)*26+24*S(q):.0f}" cy="{y-150*q:.0f}" r="{(24+34*q)*a:.0f}" fill="#fff" opacity="{(1-q)*.85*a:.2f}"/>'
    o+=f'<g transform="translate({dx:.1f},{dy:.1f})">{g}</g><g transform="translate({dx*.5:.1f},0)">{PALMS}</g>'
    fl=max(0,1-abs(t-.385)/.022)
    if fl: o+=f'<rect width="1080" height="1920" fill="#fff3b0" opacity="{.8*fl:.2f}"/>'
    return o+BAR+f'<rect y="1735" width="1080" height="185" fill="#ff5a1a" opacity="{.16*E:.2f}"/><g transform="translate(0,-105)">{thatch()}</g>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920),device_scale_factor=.5)
        for i in range(NF):
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+defs+vol(i/NF)+'</svg>');await g.screenshot(path=f'vf/{i:03d}.png')
        await b.close()
asyncio.run(main())
