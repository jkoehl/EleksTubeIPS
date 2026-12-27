exec(open('pbase.py').read())
W0='M0 1480C300 1480 520 1400 760 1180C960 990 1060 700 1330 610C1560 540 1760 640 1780 830C1710 750 1610 730 1540 775C1420 850 1450 1110 1610 1290C1770 1450 2000 1480 2434 1480V1830H0z'
STK=['M560 1500C800 1400 980 1160 1080 960S1260 720 1400 690','M760 1560C960 1450 1120 1230 1190 1030S1330 800 1450 750','M980 1600C1150 1500 1260 1330 1290 1160S1370 900 1470 800','M1240 1620C1370 1560 1420 1450 1410 1320S1390 1050 1450 900']
def tile(t):
    o=f'<path d="{W0}" fill="url(#wv)"/><path d="{W0[:W0.index('V1830')]}" fill="none" {K}/><path d="M1540 775C1420 850 1450 1110 1610 1290C1680 1360 1760 1400 1840 1430C1600 1420 1380 1250 1350 1050C1330 880 1420 760 1540 775z" fill="#0a5f86"/>'
    for k,p in enumerate(STK): o+=f'<path d="{p}" fill="none" stroke="{["#b8fff2","#7df0e6"][k%2]}" stroke-width="{22-3*k}" stroke-linecap="round" stroke-dasharray="190 70" stroke-dashoffset="{-260*((6*t+k*.3)%1):.0f}"/>'
    r=random.Random(4)
    pts=[(1080+ (k/15)*700, 690-120*math.sin(math.pi*min(1,k/15*1.05))+ (max(0,k-11)**2)*11) for k in range(16)]
    for ring,c in((26,'#160a08'),(0,'#fff')):
        for k,(x,y) in enumerate(pts): o+=f'<circle cx="{x:.0f}" cy="{y+9*S(t,6,k*.21):.0f}" r="{46+16*((k*7)%3)+ring*.5:.0f}" fill="{c}"/>'
    for k,(x,y) in enumerate(pts[::2]): o+=f'<circle cx="{x-14:.0f}" cy="{y+18+9*S(t,6,k*.42):.0f}" r="26" fill="#c8f6f4"/>'
    for k in range(16):
        q=(5*t+r.random())%1;x=1200+r.random()*560+230*q;y=600-r.random()*60-190*q+420*q*q
        o+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{(1-q)*20+6:.0f}" fill="#fff" stroke="#160a08" stroke-width="6"/>'
    # foam at the base
    for ring,c in((12,'#160a08'),(0,'#fff')):
        for k in range(9): o+=f'<circle cx="{1560+k*52}" cy="{1452+12*S(t,6,k*.27):.0f}" r="{34+10*(k%3)+ring}" fill="{c}"/>'
    a=-9+4*S(t,4);by=1352+16*S(t,4,.2)
    g=G[6]
    hp=f'<g transform="translate(1905,{by:.0f}) rotate({a:.1f})"><path d="M-370 30Q-300 -34 60 -26Q330 -22 440 -92Q400 50 60 66Q-250 70 -370 30z" fill="#ffd23f" {K}/><path d="M-300 26Q0 30 370 -40" stroke="#ff3f74" stroke-width="22" fill="none"/><g transform="translate(20,-20) rotate({-a*.8+5*S(t,4,.3):.1f}) scale(.47) translate(-540,-1810)">{g[1]}{g[2]}<g transform="translate(-108,-770) scale(1.2)">{coco()}</g>{POST[6]}</g></g>'
    pn=f'<g transform="translate(330,{1530+18*S(t,4,.5):.0f}) rotate({8*S(t,4):.1f}) scale(.62) translate(-540,-1700)">{coco()}</g>'
    tk=f'<g transform="translate(2370,0)"></g>'
    return o+pn+hp
def frame(i):
    t=i/NF;x=t*PITCH;tl=uniq(tile(t))
    gr='<linearGradient id="wv" x2="0" y2="1"><stop stop-color="#4fe6dc"/><stop offset=".5" stop-color="#14b0c4"/><stop offset="1" stop-color="#0b6f9a"/></linearGradient>'
    o=''.join(f'<g transform="translate({X:.1f},0)">{tl}</g>' for X in(x-2*PITCH,x-PITCH,x) if X<1150 and X+PITCH>-500)
    fw=''.join(f'<path d="M{-240+(k%2)*60+120*((8*t)%1):.1f} {y}'+'q30-24 60 0t60 0'*13+'" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="12"/>' for k,y in enumerate((1600,1660,1715)))
    return gr+SKY+waves(t,1,.4)+PALMS+o+fw+BAR+TH
render('wave',frame)
