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

def limb(p,w,c): return f'<path d="{p}" fill="none" stroke="#160a08" stroke-width="{w+28}" stroke-linecap="round" stroke-linejoin="round"/><path d="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def hand(x,y,c,a=0):
    f='M-42 -20L-62 -92M-14 -34L-20 -122M16 -34L22 -118M42 -18L62 -84M44 16L98 -14'
    return f'<g transform="translate({x},{y}) rotate({a})"><path d="{f}" stroke="#160a08" stroke-width="58" stroke-linecap="round"/><circle r="66" fill="{c}" {K}/><path d="{f}" stroke="{c}" stroke-width="32" stroke-linecap="round"/><circle r="56" fill="{c}"/></g>'
def fist(x,y,c): return f'<rect x="{x-62}" y="{y-58}" width="124" height="116" rx="46" fill="{c}" {K}/><path d="M{x-54} {y-18}h62M{x-56} {y+16}h64" stroke="#160a08" stroke-opacity=".55" stroke-width="9" stroke-linecap="round"/>'
def leiN():
    o=''
    for k in range(-4,5):
        o+=f'<g transform="translate({540+k*58},{1235-abs(k)**1.7*17:.0f}) rotate({k*14})">{flower(0,0,.48,["#ff3f74","#ffd23f","#ff8a2a","#fff6e2"][k%4])}</g>'
    return o
def eyes(col,r=1,lash=0,lid=0,skin=''):
    e=lambda x:f'<ellipse cx="{x}" cy="690" rx="{50*r}" ry="{40*r}" fill="#fff" stroke="#160a08" stroke-width="11"/><circle cx="{x+(4 if x<540 else -4)}" cy="694" r="{31*r}" fill="{col}"/><circle cx="{x+(4 if x<540 else -4)}" cy="694" r="{17*r}" fill="#160a08"/><circle cx="{x-9}" cy="680" r="11" fill="#fff"/>'
    o=e(440)+e(640)
    if not lid: o+=two(f'<path d="M382 706Q440 724 498 706L496 748H384z" fill="{skin}"/><path d="M388 712Q440 728 492 712" fill="none" stroke="#160a08" stroke-width="11" stroke-linecap="round"/>')
    if lash: o+=two('<path d="M388 684Q400 648 445 645Q480 647 494 680" fill="none" stroke="#160a08" stroke-width="20" stroke-linecap="round"/><path d="M394 672l-28-14M414 654l-18-22" stroke="#160a08" stroke-width="12" stroke-linecap="round"/>')
    if lid: o+=two(f'<path d="M384 684Q440 615 496 684Q440 664 384 684z" fill="{skin}" stroke="#160a08" stroke-width="11" stroke-linejoin="round"/>')
    return o
def grin(w=150,y=850,h=100,n=8,lip='#c9525a'):
    p=f'M{540-w} {y}Q540 {y+34} {540+w} {y}Q{540+w*.72:.0f} {y+h} 540 {y+h+6}Q{540-w*.72:.0f} {y+h} {540-w} {y}z'
    t=''.join(f'<path d="M{540-w+k*2*w/n:.0f} {y-20}v{h}" stroke="#b9a99a" stroke-width="6"/>' for k in range(1,n))
    return f'<clipPath id="b"><path d="{p}"/></clipPath><path d="{p}" fill="#fff" stroke="{lip}" stroke-width="30" stroke-linejoin="round"/><g clip-path="url(#b)">{t}<path d="M{540-w} {y+h*.86:.0f}Q540 {y+h*.68+34:.0f} {540+w} {y+h*.86:.0f}V{y+h+40}H{540-w}z" fill="#7a1a2a"/></g><path d="{p}" fill="none" stroke="#160a08" stroke-width="9" stroke-linejoin="round"/><path d="M{540-w-22} {y-22}q-12 24 4 42M{540+w+22} {y-22}q12 24-4 42" stroke="#160a08" stroke-width="10" fill="none" stroke-linecap="round"/>'
FACE='M318 640C312 345 768 345 762 640C768 800 735 890 655 965Q540 1035 425 965C345 890 312 800 318 640z'
JAW='M306 640C300 325 780 325 774 640C782 800 770 885 700 965Q640 1030 540 1030Q440 1030 380 965C310 885 298 800 306 640z'
def person(skin,shade,face,back,front,feat,shirt,sleeve,obj,neckline,a=-8,blush='#ff7a7a',arm='M800 1185L928 1222L884 1120',grip=None):
    ears=two(f'<path d="M330 650Q240 600 244 700Q250 800 338 800z" fill="{skin}" {K}/><path d="M312 690Q276 676 282 720Q290 756 318 762" fill="none" stroke="{shade}" stroke-width="13" stroke-linecap="round"/>')
    T='M255 1190Q330 1095 450 1070H630Q750 1095 825 1190L845 1780H235z'
    return f'''{back}{limb(arm,92,skin)}{limb("M290 1200L140 1130L165 880",92,skin)}{hand(168,830,skin,a)}{sleeve}
<path d="{T}" fill="{shirt[0]}"/><clipPath id="pc"><path d="{T}"/></clipPath><g clip-path="url(#pc)">{shirt[1]}<rect x="700" y="1050" width="200" height="760" fill="#000" opacity=".18"/></g><path d="{T}" fill="none" {K}/>
{neckline}<path d="M452 900V1090Q540 1180 628 1090V900z" fill="{skin}" {K}/><path d="M458 985Q540 1080 622 985V1030Q540 1120 458 1030z" fill="{shade}"/>
{leiN()}{ears}<path d="{face}" fill="{skin}" {K}/>{two(f'<ellipse cx="385" cy="800" rx="46" ry="30" fill="{blush}" opacity=".38"/>')}{feat}{front}{obj}{grip(skin) if grip else fist(880,1120,skin)}'''
def slv(c,l=1): return limb("M300 1195L215 1160",124,c)+limb("M790 1190L850 1206",124,c) if l else ''
NOSE=lambda sh,w=1:f'<path d="M548 720Q590 800 {540+46*w} 812Q540 836 {540-44*w} 812" fill="none" stroke="{sh}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'
def cocoS(): return '<g transform="translate(872,1102) scale(.74) translate(-540,-1700)">'+coco()+'</g>'
def pineS(): return '<g transform="translate(880,1104) scale(.78) translate(-540,-1740)">'+pine()+'</g>'
def mugS(): return '<g transform="translate(880,1070) scale(.7) translate(-540,-1670)">'+mug('#17a38b','#6fe3c6')+'</g>'
def gripR(c,low=0):
    F=[(1086,858),(1121,846),(1156,852),(1189,872)]
    o=f'<path d="M940 1078Q936 1040 962 1034Q1022 1038 1036 1096Q1046 1170 1008 1212Q970 1222 944 1206z" fill="{c}" {K}/>'
    for y,x in F: o+=f'<rect x="{x}" y="{y-19}" width="{986-x}" height="38" rx="19" fill="{c}" stroke="#160a08" stroke-width="11"/>'
    o+=f'<path d="M962 1072H1000Q1024 1120 1002 1204H962z" fill="{c}"/>'
    o+=''.join(f'<path d="M{x+13} {y-7}q-7 7 0 14" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="7" stroke-linecap="round"/>' for y,x in F)
    p='M1000 1090Q1000 1062 966 1046' if low else 'M996 1070Q990 1020 958 992'
    return o+f'<path d="{p}" fill="none" stroke="#160a08" stroke-width="58" stroke-linecap="round"/><path d="{p}" fill="none" stroke="{c}" stroke-width="35" stroke-linecap="round"/><path d="M1000 1066V1120" stroke="{c}" stroke-width="40" stroke-linecap="round"/>'
def crew(c): return f'<path d="M430 1068Q540 1230 650 1068" fill="none" stroke="#160a08" stroke-width="62"/><path d="M430 1068Q540 1230 650 1068" fill="none" stroke="{c}" stroke-width="38"/>'
def p_jack():
    h,hl='#3d2a20','#76543c'
    front=f'''<path d="M300 690C250 620 240 480 330 400C420 310 640 300 740 390C840 470 830 620 780 690C776 640 765 610 742 586C735 610 722 622 705 634C700 612 690 600 676 590C640 640 540 668 420 660C440 646 450 636 456 622C400 652 350 650 328 640C322 655 310 670 300 690z" fill="{h}" {K}/>
<path d="M340 560Q360 430 500 392M420 600Q450 470 610 410M540 610Q640 540 680 440M740 520Q740 460 700 430" fill="none" stroke="{hl}" stroke-width="17" stroke-linecap="round"/>'''
    sg='<linearGradient id="sg" x2="1" y2="1"><stop stop-color="#0c6f6a"/><stop offset=".5" stop-color="#3fe07a"/><stop offset="1" stop-color="#1a8fb0"/></linearGradient>'+two('<path d="M345 668Q350 648 385 650H490Q520 652 518 690Q512 780 440 784Q360 782 345 668z" fill="url(#sg)" stroke="#160a08" stroke-width="22" stroke-linejoin="round"/><path d="M345 672L286 660" stroke="#160a08" stroke-width="24"/>')+'<path d="M512 676Q540 660 568 676" fill="none" stroke="#160a08" stroke-width="22"/><path d="M385 740L440 670M425 755L475 690M605 740L660 670" stroke="#eafff0" stroke-width="13" stroke-linecap="round" opacity=".9"/>'
    return person('#fbd0b0','#dd9a78',FACE,'',front,NOSE('#cf8a68')+grin(120,868,64,8,'#d9777a')+sg,('#5b6067','<path d="M330 1330Q540 1260 750 1330" fill="none" stroke="#ffd23f" stroke-width="26" stroke-dasharray="46 18"/>'),slv('#5b6067'),cocoS(),crew('#474b52'),arm='M800 1185L930 1290L998 1170',grip=lambda c:gripR(c,1))
YOUNG='M314 670C300 345 780 345 766 670C770 800 734 895 652 958Q540 1018 428 958C346 895 310 800 314 670z'
def p_two():
    h,hl='#bd9260','#ecca92'
    back=f'<path d="M700 420C800 300 930 380 920 560C915 680 960 740 930 830C880 800 850 760 830 700C800 620 790 540 700 480z" fill="{h}" {K}/><path d="M770 420Q860 430 868 560Q868 660 900 740M740 440Q810 480 830 600" stroke="{hl}" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M700 380q56 20 60 90" stroke="#160a08" stroke-width="52" stroke-linecap="round" fill="none"/><path d="M700 380q56 20 60 90" stroke="#a65fd6" stroke-width="28" stroke-linecap="round" fill="none"/>'
    front=f'''<path d="M308 730C262 590 296 330 540 318C784 330 818 590 772 730C768 640 752 580 712 530Q640 440 540 440Q440 440 368 530C328 580 312 640 308 730z" fill="{h}" {K}/><path d="M334 580Q360 450 470 384M410 480Q460 400 540 368M746 580Q726 460 620 388M670 470Q630 400 570 366" fill="none" stroke="{hl}" stroke-width="15" stroke-linecap="round"/>
<path d="M300 700q-50 26-30 80M326 640q-6 60 10 110M778 700q46 24 28 76M430 334q-24-40-66-30M600 326q30-36 66-14" fill="none" stroke="{h}" stroke-width="13" stroke-linecap="round"/>
{two('<path transform="translate(284,826) scale(.85)" d="M0-28L8-8L28-6L12 8L18 28L0 16L-18 28L-12 8L-28-6L-8-8z" fill="#f2f6ff" stroke="#160a08" stroke-width="7"/>')}'''
    r=random.Random(3);tie=''.join(f'<ellipse transform="rotate({r.randint(0,180)},{x},{y})" cx="{x}" cy="{y}" rx="{r.randint(34,70)}" ry="{r.randint(18,36)}" fill="{r.choice(["#a65fd6","#b77be0","#9db36a","#a65fd6"])}"/>' for x in range(250,860,95) for y in range(1110,1500,82))
    ey=lambda x:f'<ellipse cx="{x}" cy="702" rx="53" ry="47" fill="#fff" stroke="#160a08" stroke-width="11"/><circle cx="{x}" cy="704" r="36" fill="#6b4426"/><circle cx="{x}" cy="704" r="20" fill="#160a08"/><circle cx="{x-15}" cy="690" r="13" fill="#fff"/><path d="M{x-56} 690Q{x} 636 {x+56} 690" fill="none" stroke="#160a08" stroke-width="16" stroke-linecap="round"/>'
    brow=two('<path d="M376 604Q424 568 492 592" fill="none" stroke="#6f4d33" stroke-width="21" stroke-linecap="round"/>')
    nose='<path d="M546 738Q572 792 566 806Q540 824 510 804" fill="none" stroke="#dd9a80" stroke-width="15" stroke-linecap="round"/>'
    freck=two('<g fill="#d99a78"><circle cx="372" cy="792" r="6"/><circle cx="398" cy="806" r="6"/><circle cx="424" cy="792" r="6"/></g>')
    g=grin(128,856,78,8,'#e58f90').replace('stroke-width="30"','stroke-width="17"');g=g[:g.rindex('<path d="M')]
    p=person('#fdd8bf','#e6aa8c',YOUNG,back,front,ey(436)+ey(644)+brow+nose+freck+g,('#efe6fa',tie),slv('#e6dcf5')+'<path d="M240 1150l30 40M820 1176l24 30" stroke="#a65fd6" stroke-width="42" stroke-linecap="round"/>',pineS(),crew('#d9c9ef'),-14,'#ff6f8a',arm='M800 1185L935 1238L998 1165',grip=gripR)
    return f'<g transform="translate(540,1500) scale(.96) translate(-540,-1500)">{p}</g>'
def p_three():
    h,hl='#96603a','#d79a5c'
    back=f'<path d="M300 560C240 800 250 1000 240 1120H840C830 1000 840 800 780 560z" fill="#74472a" {K}/>'
    front=f'''<path d="M590 312C340 300 258 470 260 690C262 850 226 950 216 1070C208 1170 246 1240 306 1268C372 1240 404 1180 394 1096C384 1000 326 900 328 760C330 640 390 520 590 424z" fill="{h}" {K}/><path d="M590 312C780 312 824 470 820 690C818 850 852 950 864 1070C872 1170 836 1240 776 1268C712 1240 680 1180 690 1096C700 1000 756 900 754 760C750 640 706 510 590 424z" fill="{h}" {K}/>
<path d="M550 350Q350 380 304 620M540 400Q370 470 310 700M290 800Q286 940 262 1060Q252 1140 290 1200M318 900Q352 1010 346 1110Q342 1170 322 1210M640 360Q760 410 780 620M650 420Q740 500 774 700M792 800Q796 940 820 1060Q828 1140 792 1200M764 900Q730 1010 736 1110" fill="none" stroke="{hl}" stroke-width="15" stroke-linecap="round"/>
{two('<path d="M300 806v40" stroke="#160a08" stroke-width="18"/><path d="M300 806v40" stroke="#dfe8f0" stroke-width="8"/><ellipse cx="300" cy="882" rx="24" ry="34" fill="#dfe8f0" stroke="#160a08" stroke-width="9"/><circle cx="300" cy="890" r="9" fill="#17a38b"/>')}'''
    brow=two('<path d="M374 604Q424 556 500 592" fill="none" stroke="#6b4228" stroke-width="20" stroke-linecap="round"/>')
    smile=two('<path d="M368 828Q352 862 370 900" fill="none" stroke="#c98560" stroke-width="10" stroke-linecap="round"/>')
    v='<path d="M430 1068L540 1330L650 1068z" fill="#f5bc96" '+K+'/>'
    return person('#f5bc96','#d48e68',FACE,back,front,eyes('#6b4426',1,1,skin='#f5bc96')+brow+NOSE('#c58560')+smile+grin(134,854,74,8,'#c4565c'),('#25222c','<path d="M300 1250Q330 1400 310 1500M760 1230Q740 1400 770 1500" stroke="#4a4658" stroke-width="16" fill="none"/>'),'',mugS(),v,-10,'#ff7a6a',arm='M800 1185L935 1238L998 1165',grip=gripR)
def p_four():
    h,hl='#2e2320','#7d6a60'
    front=f'''{two('<path d="M304 706C274 640 276 540 312 478L372 500C346 560 332 630 336 700z" fill="#8d8781" '+K+'/><path d="M300 660Q292 590 318 520M322 670Q318 600 342 530" fill="none" stroke="#d6d2cc" stroke-width="10" stroke-linecap="round"/>')}
<path d="M300 560C284 440 340 340 450 304C520 280 600 286 660 312L706 296L700 332L762 334L744 366L802 390L776 414L816 456L786 470L812 520L780 560C764 520 748 490 716 466C650 418 600 420 540 424Q440 420 372 474C336 502 316 530 300 560z" fill="{h}" {K}/>
<path d="M350 470Q390 370 500 336M430 412Q490 350 590 336M530 396Q600 356 664 366M630 400Q690 390 730 430M690 376Q740 396 762 440" fill="none" stroke="{hl}" stroke-width="13" stroke-linecap="round"/>
{two('<path d="M446 1016L352 1084L366 1262L512 1150z" fill="#a3a9ab" '+K+'/><path d="M392 1086L402 1204M430 1056L446 1180" stroke="#d3d8d9" stroke-width="13" opacity=".9"/>')}'''
    r=random.Random(5);st=''
    for _ in range(230):
        x,y=r.randint(325,755),r.randint(832,1018)
        if abs(x-540)<112 and 872<y<938: continue
        if y<870 and (abs(x-540)>120 and abs(x-540)<175): continue
        st+=f'<path d="M{x} {y}l3 13" stroke="{r.choice(["#7d685b","#e4d8cb","#5d4a40","#a08c7e"])}" stroke-width="7" stroke-linecap="round"/>'
    beard=f'<clipPath id="b"><path d="{JAW}"/></clipPath><g clip-path="url(#b)"><path d="M300 770Q340 850 400 868Q450 836 540 832Q630 836 680 868Q740 850 780 770V1040H300z" fill="#a98570" opacity=".6"/>{st}</g><path d="{JAW}" fill="none" {K}/>'
    gl=two('<path d="M330 628Q420 616 504 632Q520 640 514 680Q504 768 470 774Q410 784 362 770Q334 750 330 628z" fill="#fff0dc" fill-opacity=".25" stroke="#262b38" stroke-width="25" stroke-linejoin="round"/><path d="M334 640L286 634" stroke="#262b38" stroke-width="28"/>')+'<path d="M508 654Q540 636 572 654" fill="none" stroke="#262b38" stroke-width="28"/><path d="M366 742l46-76M616 742l46-76" stroke="#fff" stroke-width="11" stroke-linecap="round" opacity=".8"/>'
    brow='<path d="M372 594Q430 572 502 598" fill="none" stroke="#3a2a22" stroke-width="25" stroke-linecap="round"/><path d="M580 572Q648 520 712 570" fill="none" stroke="#3a2a22" stroke-width="25" stroke-linecap="round"/><path d="M450 512Q540 500 640 494M480 542Q540 536 590 532" fill="none" stroke="#cf8b6c" stroke-width="9" stroke-linecap="round"/>'
    mouth='<path d="M446 908Q560 932 652 868" fill="none" stroke="#160a08" stroke-width="17" stroke-linecap="round"/><path d="M652 840q26 24 6 54" fill="none" stroke="#160a08" stroke-width="12" stroke-linecap="round"/><path d="M690 812q24 34 6 76" fill="none" stroke="#b9704f" stroke-width="10" stroke-linecap="round"/><path d="M496 942Q556 948 604 922" fill="none" stroke="#c0605a" stroke-width="17" stroke-linecap="round"/>'
    pl='<g opacity=".75">'+''.join(f'<path d="M{x} 1050V1790" stroke="#c9cecf" stroke-width="32"/><path d="M{x+58} 1050V1790" stroke="#666c70" stroke-width="16"/>' for x in range(250,860,120))+''.join(f'<path d="M220 {y}H860" stroke="#d8dcdd" stroke-width="26" opacity=".7"/><path d="M220 {y+56}H860" stroke="#666c70" stroke-width="15"/>' for y in range(1130,1780,120))+'</g><path d="M540 1200V1790" stroke="#3c4144" stroke-width="10"/>'+''.join(f'<circle cx="566" cy="{y}" r="15" fill="#eef1f2" stroke="#160a08" stroke-width="7"/>' for y in(1330,1450,1700))
    v='<path d="M430 1060L540 1290L650 1060z" fill="#f0ad8a" '+K+'/>'
    return person('#f0ad8a','#cb8362',JAW,'',front,beard+eyes('#5c7486',.92,0,1,'#f0ad8a')+brow+NOSE('#b9704f',1.15)+mouth+gl,('#8b9194',pl),slv('#8b9194')+'<path d="M232 1140l42 58M830 1168l-14 58" stroke="#c9cecf" stroke-width="22"/>','<g transform="translate(880,1070) scale(.7) translate(-540,-1670)">'+mug('#e0672b','#ffb25c')+'</g>',v,-6,arm='M800 1185L930 1290L998 1170',grip=gripR)
A2=lambda:tent(W(2,(500,1650),(100,1570))+W(1,(1500,1580),(1050,1450),(560,1440),(200,1370),(66,1180),(230,1010),(800,960),(990,760),(960,520),(840,420),(735,480),(770,590)),300,56,1)
def armA(): return '<clipPath id="fr2"><path d="M1000 1300H9000V1920H1000z"/></clipPath><g clip-path="url(#fr2)">'+A2()+'</g>'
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
{armBback()}{mir(armBback())}{A2()}{mir(A2())}{at(0,p_jack())}{at(5,p_four())}
{at(1,p_two())}{at(4,p_three())}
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
from purple import purple
out=purple(out)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920))
        for i in range(6):
            d=defs.replace('viewBox="0 0 1080 1920"',f'viewBox="{i*P0} 0 1080 1920"')
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+d+out+'</svg>');await g.screenshot(path=f'family/octopus-family-{i+1}.png')
        await b.close()
asyncio.run(main())
from PIL import Image
o=Image.new('RGB',(6*270+5*90+60,540+300),'#15121c')
for i in range(6):
    im=Image.open(f'family/octopus-family-{i+1}.png').convert('RGB');o.paste(im.resize((270,480),3),(30+i*360,30));o.paste(im.resize((135,240),3),(200+i*270,560))
o.save('check4.png')
z=Image.new('RGB',(4*480,853))
for k,i in enumerate((0,1,4,5)): z.paste(Image.open(f'family/octopus-family-{i+1}.png').convert('RGB').resize((480,853),3),(k*480,0))
z.save('zoom.png');o.crop((0,0,o.width,540)).save('octopus-family-preview.png')
