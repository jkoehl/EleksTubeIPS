exec(open('pbase.py').read())
def shark(t):
    a=7*S(t,2*STEP)
    uke=f'<g transform="translate(540,1330) rotate({-28+a*.3:.1f})"><rect x="70" y="-34" width="330" height="68" rx="14" fill="#6b3a18" {K}/><rect x="370" y="-52" width="120" height="104" rx="22" fill="#8a4a1a" {K}/><path d="M-250 0C-250-150-110-160-60-105C-10-150 130-130 130 0C130 130-10 150-60 105C-110 160-250 150-250 0z" fill="#ffb21f" {K}/><circle cx="-20" cy="0" r="46" fill="#3a1a0c" {K}/><path d="M-170-18H400M-170 0H400M-170 18H400" stroke="#fff6e2" stroke-width="6"/><rect x="-190" y="-48" width="32" height="96" rx="10" fill="#6b3a18" {K}/></g>'
    fin=f'<path d="M230 1130Q300 1190 470 {1300+18*S(t,2*STEP):.0f}Q380 1400 220 1330z" fill="#5a93bd" {K}/>'
    return G[7][1]+G[7][2]+EX[7]+uke+fin
def parrot(t):
    g=G[2];lei=''.join(f'<g transform="translate({540+k*76},{1010-abs(k)**1.7*16:.0f}) rotate({k*14})">{flower(0,0,.62,["#ff3f74","#ffd23f","#fff6e2"][k%3])}</g>' for k in range(-4,5))
    crest=re.sub(r'rotate\((-?\d+)\)" d="M-50 0',lambda m:f'rotate({int(m[1])+6*S(t,STEP,int(m[1])*.01):.1f})" d="M-50 0',g[1])
    return crest+g[2]+lei+f'<g transform="translate(0,{8*S(t,2*STEP):.1f}) translate(-54,-560) scale(1.1)">{coco()}</g>'
from purple import purple
def octo(t): return purple(octo0(t))
def octo0(t):
    g=G[8]
    def drink(x,a,c,h): return f'<g transform="translate({x},{980+20*S(t,STEP,a):.0f}) rotate({8*S(t,STEP,a+.2):.1f}) scale(.52) translate(-540,-1700)">{mug(c,h)}</g>'
    arms=''
    for x0,x1,a in((280,30,0),(800,1050,.5)):
        d=f'M{x0} 1350C{(x0+x1)/2:.0f} 1440 {x1} 1330 {x1} 1070'
        arms+=f'<path d="{d}" fill="none" stroke="#160a08" stroke-width="112" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#a04be0" stroke-width="84" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#f0b8ff" stroke-width="24" stroke-dasharray="1 50" stroke-linecap="round"/>'
    grin='<path d="M390 1010Q540 1170 690 1010Q540 1070 390 1010z" fill="#4a0a2a" '+K+'/>'
    return arms+g[1]+g[2]+grin+drink(20,0,'#e0672b','#ffb25c')+drink(1060,.5,'#17a38b','#6fe3c6')
def frame(i):
    t=i/NF;ch=[(shark(t),shoes(t,0,'#3f6f94',130),0,.66,0),(octo(t),purple(shoes(t,.33,'#8d35d6',150)),.33,.62,-811),(parrot(t),shoes(t,.66,'#ffc22e',120),.66,.68,-1622)];o=''
    for g,f,p,sc,off in ch:
        x=(540+off+i*PITCH/NF)%PITCH
        for X in(x,x-PITCH):
            if -560<X<1640:o+=walk(g,f,t,p,X,sc)
    return SKY+waves(t)+PALMS+BAR+uniq(o)+TH
render('mugs',frame)
