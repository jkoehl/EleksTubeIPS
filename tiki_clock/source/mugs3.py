import re,asyncio,math
from playwright.async_api import async_playwright
src=open('gen.py').read().split('def svg(d)')[0]; exec(src)
P={0:'M90 0H310L400 90V530L310 620H90L0 530V90Z',1:'M125 90L220 0V620M130 620H310',2:'M0 125V90L90 0H310L400 90V210L20 600V620H350',
3:'M0 125V90L90 0H310L400 90V220L310 300L400 390V530L310 620H90L0 530V500M250 300H200',4:'M290 590V0L0 400V430H370',5:'M350 0H30V270H300L400 360V530L310 620H90L0 530V500',
6:'M400 125V90L310 0H90L0 90V530L90 620H310L400 530V360L310 280H60',7:'M50 0H400V70L195 575',8:'M90 0H310L390 80V220L310 300L400 390V530L310 620H90L0 530V390L90 300L10 220V80ZM150 300H250',
9:'M0 500V530L90 620H310L400 530V90L310 0H90L0 90V260L90 340H340'}
def num(d,rim,inner=''):
    p=P[d]
    f=lambda w,c,e='':f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="bevel" stroke-linecap="square" {e}/>'
    return f'<g transform="translate(340,880)">{inner}{f(214,"#160a08")}{f(180,rim)}{f(146,"#160a08")}{f(122,"url(#cream)")}{f(8,"#c98a3a","""opacity=".55" """)}</g>' if not inner else f'<g transform="translate(340,880)">{f(214,"#160a08")}{inner}{f(180,rim)}{f(146,"#160a08")}{f(122,"url(#cream)")}</g>'
K='stroke="#160a08" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"'
OMB={'#e0a23a':'#7a3a12','#7fb07a':'#2f4a5a','#9a8cf0':'#7a2a9a','#c96a2b':'#4a1d0c','#9fb6c0':'#2f5d63','#e8352f':'#8a0f3a','#e9d6a8':'#a8743a','#ffb21f':'#d1430f','#1fb8c4':'#123f8a','#5a93bd':'#17305e','#8d35d6':'#0f8f8a','#6a3a34':'#1a0c14'}
DRIP={'#e0a23a':(400,'#17a38b','#8ff5dc'),'#9a8cf0':(450,'#ff5fa0','#ffc4dc'),'#c96a2b':(440,'#17a38b','#7ff0d2'),'#9fb6c0':(430,'#4f9a4a','#b6e88a'),'#e9d6a8':(420,'#0f8f8a','#7ff0e0'),'#1fb8c4':(470,'#ff8a2a','#ffd98a'),'#8d35d6':(420,'#ff5fa0','#ffc4dc'),'#ffb21f':(480,'#8a3a0c','#ffb25c')}
def drips(y,c,h,seed):
    r=random.Random(seed);p=f'M60 {y-60}H1020V{y+90}';hl='';x=1020
    while x>90:
        w=r.choice([62,74,86]);side=x<290 or x>860
        l=r.randint(190,620) if side else r.randint(60,130)
        p+=f'V{y+l}a{w/2} {w/2} 0 0 1 -{w} 0V{y+110}a14 14 0 0 0 -28 0'
        hl+=f'<path d="M{x-w+20} {y+70}V{y+l-6}" stroke="{h}" stroke-width="13" stroke-linecap="round" opacity=".85"/><circle cx="{x-w/2}" cy="{y+l+4}" r="9" fill="{h}"/>'
        x-=w+28
    return f'<path d="{p}V{y-60}z" transform="translate(9,16)" fill="#000" opacity=".3"/><path d="{p}V{y-60}z" fill="{c}" stroke="#160a08" stroke-width="7"/>{hl}'
def barn(pts):
    s=''
    for x,y,q in pts:
        s+=f'<g transform="translate({x},{y}) scale({q})"><path d="M-46 30L-22-30H22L46 30Q0 48-46 30z" fill="#f2e6cf" stroke="#160a08" stroke-width="10"/><ellipse cy="-28" rx="23" ry="13" fill="#3a2a2a" stroke="#160a08" stroke-width="7"/><path d="M-14-8L-24 26M0-6V32M14-8L24 26" stroke="#a89070" stroke-width="7"/></g>'
    return s
def kelp(x,y,l,f=1):
    p=f'M{x} {y}'+''.join(f'q{f*(40 if k%2 else -40)} -{l/8} 0 -{l/4}' for k in range(4))
    return f'<path d="{p}" fill="none" stroke="#160a08" stroke-width="44" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#2f9a4e" stroke-width="28" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#9be86a" stroke-width="6" stroke-linecap="round"/>'
def rope(y,x=60,w=960):
    return f'<path d="M{x} {y}H{x+w}" stroke="#160a08" stroke-width="54"/><path d="M{x} {y}H{x+w}" stroke="#d9a55a" stroke-width="40"/>'+''.join(f'<path d="M{k} {y+20}l22-40" stroke="#7a4313" stroke-width="8"/>' for k in range(x,x+w,30))
def net():
    return '<g fill="none" stroke="#160a08" stroke-width="20">'+(n:=''.join(f'<path d="M{x} 380L{x+900} 1880M{x+900} 380L{x} 1880"/>' for x in range(-900,1100,150)))+'</g><g fill="none" stroke="#d9a55a" stroke-width="11">'+n+'</g>'
CARVE={'#e0a23a':'','#7fb07a':'<g stroke="#2f4a3a" stroke-width="12" fill="none" stroke-linecap="round"><path d="M190 900q40 30 30 90M200 1040q30 30 20 80M890 900q-40 30-30 90M250 1500q40 60 100 80M830 1500q-40 60-100 80"/></g>','#9a8cf0':'<g fill="#6a4fc0" opacity=".7"><ellipse cx="190" cy="950" rx="26" ry="20"/><ellipse cx="170" cy="1420" rx="24" ry="18"/><ellipse cx="900" cy="1000" rx="26" ry="20"/><ellipse cx="915" cy="1450" rx="22" ry="17"/><ellipse cx="230" cy="1560" rx="16" ry="12"/></g>',
'#c96a2b':'<g stroke="#4a1d0c" stroke-width="13" fill="none" opacity=".8">'+''.join(f'<path d="M{x} 460Q{x+14} 1100 {x} 1810"/>' for x in(215,300,540,780,865))+'</g>'+''.join(f'<rect y="{y}" x="100" width="900" height="52" fill="#59636b" stroke="#160a08" stroke-width="10"/><path d="M100 {y+14}H1000" stroke="#c5d2d8" stroke-width="8"/>' for y in(1240,1625)),
'#9fb6c0':'<g fill="#4f656e" opacity=".55">'+''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.7}"/>' for x,y,r in[(250,1010,20),(290,1130,13),(840,1020,17),(800,1110,11),(240,1420,16),(850,1390,20),(300,1620,14),(780,1620,16)])+'</g>',
'#e8352f':'<g fill="none" stroke="#7a0f1f" stroke-width="13">'+''.join(f'<path d="M{x} {y}q38 46 76 0"/>' for k,y in enumerate(range(790,1760,70)) for x in range(170+(k%2)*38,900,76))+'</g>',
'#e9d6a8':'<g fill="none" stroke="#6b4420" stroke-width="9"><path d="M700 440l-30 70 40 50-24 60M850 620l-30 60 30 50M190 780l50 50-10 70 40 50M900 940l-50 60 20 60"/></g>',
'#1fb8c4':net(),
'#5a93bd':'<g stroke="#17305e" stroke-width="16" fill="none"><path d="M215 960q30 40 0 80M225 1050q30 40 0 80M235 1140q30 40 0 80M865 960q-30 40 0 80M855 1050q-30 40 0 80M845 1140q-30 40 0 80"/></g>',
'#8d35d6':'<g fill="none" stroke="#d6a0ff" stroke-width="9" opacity=".8">'+''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in[(245,960,24),(250,1300,18),(835,960,22),(830,1310,20),(300,1600,24),(780,1600,24),(540,1690,28)])+'</g>',
'#6a3a34':''.join(f'<path d="{q}" fill="none" stroke="#ff5a1a" stroke-width="26" stroke-linejoin="round"/><path d="{q}" fill="none" stroke="#ffd23f" stroke-width="10" stroke-linejoin="round"/>' for q in['M250 800L200 960 250 1060 170 1250 230 1370 150 1560','M830 800L890 980 830 1080 920 1260 850 1390 940 1570','M470 1540L520 1620 480 1680 540 1760']),
'#ffb21f':''}
def body(p,c,det=''):
    o=OMB[c];d=DRIP.get(c)
    det=re.sub(r'<ellipse cx="540" cy="1250" rx="330" ry="520" fill="#ff8a2a"/>','',det)
    return f'''<clipPath id="b"><path d="{p}"/></clipPath><linearGradient id="om" x2="0" y2="1"><stop offset=".25" stop-color="{o}" stop-opacity="0"/><stop offset="1" stop-color="{o}" stop-opacity=".95"/></linearGradient>
<path d="{p}" fill="{c}"/><g clip-path="url(#b)"><rect y="380" width="1080" height="1450" fill="url(#om)"/>{det}{CARVE[c]}{drips(*d,seed=len(c)+d[0]) if d else ""}<rect width="1080" height="1920" filter="url(#speck)"/><rect width="1080" height="1920" fill="url(#shade)"/>
<path d="{p}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="16" transform="translate(20,18)"/><path d="M0 1782H1080V1920H0z" fill="#b98a5a"/><path d="M0 1782H1080" stroke="#160a08" stroke-width="8"/></g><path d="{p}" fill="none" {K}/>'''
def eye(x,y,r=62,iris='#160a08',w='#fff6d8',px=0,py=0): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{w}" {K}/><circle cx="{x+px}" cy="{y+py}" r="{r*.5}" fill="{iris}"/><circle cx="{x+px-r*.17}" cy="{y+py-r*.2}" r="{r*.15}" fill="#fff"/>'
def two(f): return f+f'<g transform="translate(1080,0) scale(-1,1)">{f}</g>'
def straw(x,c,a=14): return f'<rect transform="rotate({a},{x},480)" x="{x-17}" y="215" width="34" height="330" rx="14" fill="{c}" {K}/>'
def umb(x,y,s=1): return f'<g transform="translate({x},{y}) rotate(-14) scale({s})"><path d="M0 0V260" stroke="#e8c98a" stroke-width="14"/><path d="M-160 10Q0-150 160 10Z" fill="#ff4f6d" {K}/><path d="M-55 10Q-30-60 0-70Q30-60 55 10Z" fill="#ffd23f"/></g>'
def mint(x,y): return ''.join(f'<path transform="translate({x},{y}) rotate({a})" d="M0 0Q-60-80 0-170Q60-80 0 0z" fill="{c}" {K}/>' for a,c in[(-50,'#1d9a60'),(50,'#1d9a60'),(0,'#3fd488')])
def rim(x,w,y,c): return f'<rect x="{x}" y="{y}" width="{w}" height="70" rx="30" fill="{c}" {K}/>'
G={}
G[0]=('#0f6a5c',umb(330,330)+straw(690,'#2fe0c0')+flower(560,420,.75),
 two('<path d="M200 800L70 850V1150L170 1200z" fill="#8a431a" '+K+'/>')+body('M190 460H890L940 1120L870 1810H210L140 1120Z','#c96a2b','<path d="M170 1690H910M150 1010H240M150 1090H230M930 1010H840M930 1090H850" stroke="#7a3512" stroke-width="22"/>'+''.join(f'<path d="M{x} 1700l40 90l40-90z" fill="#ffc24a"/>' for x in range(200,880,80)))+rim(165,750,430,'#e8944a')
 +two('<path d="M250 540L500 640V690L230 600z" fill="#5a230a" '+K+'/>'+eye(370,700,56,px=12)) ,'#e23b2e','<path d="M60 40H340V580H60z" fill="#4a0a12"/><path d="M80 560Q200 380 320 560z" fill="#ff5d73"/><path d="M80 60h240v95h-240z" fill="#fff" /><path d="M140 60v95M200 60v95M260 60v95" stroke="#160a08" stroke-width="10"/>')
G[1]=('#a8481f',mint(420,440)+straw(650,'#ff4f6d')+flower(520,410,.6,'#ffd23f'),
 two('<path d="M215 760L120 800V1230L210 1290z" fill="#6f8792" '+K+'/>')+body('M260 440H820L880 760L920 1480L800 1810H280L160 1480L200 760Z','#9fb6c0','<path d="M230 1330l60 40M810 1240l70 30M300 1530l-60 50M760 1540l50 60" stroke="#5f7681" stroke-width="16"/><path d="M190 770Q540 850 890 770V900H190z" fill="#4d626d" opacity=".55"/>')
 +'<path d="M190 640Q540 560 890 640L870 770Q540 700 210 770Z" fill="#b9ccd4" '+K+'/>'+two('<path d="M235 800H400L385 890Q300 920 245 880z" fill="#1c262b" '+K+'/><circle cx="325" cy="845" r="22" fill="#ffb52b"/>')+'<path d="M330 1700Q540 1640 750 1700Q540 1760 330 1700z" fill="#5f7681" '+K+'/>','#ff9a2e','')
G[2]=('#7a2a86',straw(720,'#ffd23f',18)+''.join(f'<path transform="translate(540,470) rotate({a})" d="M-50 0Q-70-140 0-240Q70-140 50 0z" fill="{c}" {K}/>' for a,c in[(-42,'#ff8a2a'),(42,'#ff8a2a'),(-15,'#ffd23f'),(15,'#ffd23f')]),
 body('M540 410C810 410 880 600 880 860C930 1300 880 1650 780 1810H300C200 1650 150 1300 200 860C200 600 270 410 540 410Z','#e8352f','<ellipse cx="540" cy="1250" rx="330" ry="520" fill="#ff8a2a"/>')
 +two('<path d="M205 860C90 1040 80 1400 210 1640C290 1450 290 1080 205 860z" fill="#1f7fe0" '+K+'/><path d="M170 1130Q220 1180 255 1140M160 1290Q215 1340 250 1290" stroke="#ffd23f" stroke-width="22" fill="none"/>')
 +two('<ellipse cx="380" cy="640" rx="125" ry="110" fill="#fff6e2" '+K+'/>'+eye(395,635,52))+'<path d="M450 610Q540 540 630 610Q640 730 540 800Q440 730 450 610z" fill="#ffc22e" '+K+'/><path d="M462 690Q540 720 618 690" stroke="#160a08" stroke-width="12" fill="none"/>'
 +two('<path d="M330 1815v-50h50v-20h50v70z" fill="#ffc22e" '+K+'/>'),'#17a38b','')
G[3]=('#b01f5b',umb(720,330)+straw(420,'#2fe0c0',-12)+flower(560,420,.6),
 body('M540 430C880 430 960 640 940 900C930 1080 880 1220 850 1320V1810H230V1320C200 1220 150 1080 140 900C120 640 200 430 540 430Z','#e9d6a8','<path d="M150 1010Q230 1080 250 1300M930 1010Q850 1080 830 1300" stroke="#c9b48a" stroke-width="22" fill="none"/><path d="M230 1650H850V1810H230z" fill="#fffaf0"/>'+''.join(f'<path d="M{x} 1660V1810" stroke="#160a08" stroke-width="12"/>' for x in range(320,850,88)))
 +'<path d="M230 1655H850" '+K+'/>'+two('<path d="M250 620Q360 540 470 640Q460 780 350 780Q240 770 250 620z" fill="#1d0d14" '+K+'/>')+flower(352,672,.62)+flower(728,672,.62)+'<path d="M480 500l60-40 60 40-60 40z" fill="#17a38b" '+K+'/>','#17a38b','')
def bamb():
    s=''
    for x,t,c in[(130,560,'#4f9a35'),(785,540,'#4f9a35'),(290,470,'#79c248'),(625,480,'#79c248'),(455,430,'#93d95a')]:
        s+=f'<rect x="{x}" y="{t}" width="170" height="{1810-t}" rx="26" fill="url(#bs)" {K}/><rect x="{x+28}" y="{t+30}" width="24" height="{1740-t}" rx="12" fill="#e4ffb0" opacity=".45"/>'
        for y in(t+190,t+560,t+930): s+=f'<rect x="{x-8}" y="{y}" width="186" height="34" rx="16" fill="#3a7a26" {K}/>'
        s+=f'<ellipse cx="{x+85}" cy="{t+8}" rx="85" ry="26" fill="#d9f2a0" {K}/>'
    for y in(1650,1690,1730): s+=f'<rect x="112" y="{y}" width="856" height="42" rx="20" fill="#d9a55a" {K}/>'
    return s
G[4]=('#1c4f9c',straw(420,'#ff4f6d',-10)+mint(700,470)+flower(560,420,.55,'#ffd23f'),bamb()+two('<path d="M290 590L490 640V690L280 650z" fill="#1f4a14" '+K+'/>'+eye(390,715,56,px=8))+'<path d="M500 700L540 640L580 700L600 770H480z" fill="#ffc24a" '+K+'/>','#e23b2e','')
G[5]=('#0d6f8c',''.join(f'<path transform="translate(540,540) rotate({a})" d="M-60 0Q-75-180 0-{l}Q75-180 60 0z" fill="{c}" {K}/>' for a,l,c in[(-68,330,'#157a4e'),(68,330,'#157a4e'),(-38,340,'#1d9a60'),(38,340,'#1d9a60'),(-14,330,'#3fd488'),(14,330,'#3fd488')]),
 body('M540 490C830 490 940 760 940 1120C940 1500 860 1700 760 1810H320C220 1700 140 1500 140 1120C140 760 250 490 540 490Z','#ffb21f','<g stroke="#c96a0c" stroke-width="16">'+''.join(f'<path d="M{x} 400l1100 1450M{x+1100} 400l-1100 1450"/>' for x in range(-1100,1100,140))+'</g>')
 +'<path d="M205 610H875" stroke="#160a08" stroke-width="34"/>'+two('<path d="M225 600H500Q510 760 370 765Q235 760 225 600z" fill="#1d1230" '+K+'/><path d="M275 640l70 0-50 70z" fill="#ff5fa0"/>')+'<path d="M420 1715Q540 1790 660 1715" fill="none" stroke="#160a08" stroke-width="26" stroke-linecap="round"/>','#e8352f','')
sp=''.join(f'<path transform="translate({540+430*math.cos(a)},{1140+640*math.sin(a)}) rotate({math.degrees(math.atan2(math.sin(a)/640,math.cos(a)/430))+90})" d="M-48 20L0-95L48 20z" fill="#ffe08a" {K}/>' for a in[math.radians(i*18+9) for i in range(20)])
G[6]=('#c2501f',straw(690,'#ff4f6d')+umb(390,320,.85),
 two('<path d="M150 1050L20 940V1360L150 1270z" fill="#ff8a2a" '+K+'/>')+sp+body('M540 480C860 480 975 800 975 1150C975 1520 840 1800 540 1800C240 1800 105 1520 105 1150C105 800 220 480 540 480Z','#1fb8c4','<ellipse cx="540" cy="1370" rx="400" ry="560" fill="#d8fff2"/><g fill="#0c7f92"><circle cx="230" cy="800" r="34"/><circle cx="850" cy="800" r="34"/><circle cx="540" cy="560" r="34"/><circle cx="450" cy="530" r="22"/><circle cx="640" cy="530" r="22"/></g>')
 +two(eye(365,670,88,px=14,py=6))+'<ellipse cx="540" cy="1712" rx="85" ry="42" fill="#ff5d73" '+K+'/><path d="M480 1712H600" '+K+'/>','#ff8a2a','')
G[7]=('#b8322e',straw(760,'#ffd23f',20)+flower(300,470,.7),
 two('<path d="M230 1080L30 1420L240 1400z" fill="#3f6f94" '+K+'/>')+body('M540 270C770 430 880 740 890 1100L850 1810H230L190 1100C200 740 310 430 540 270Z','#5a93bd','<path d="M540 660C780 660 830 900 820 1200L790 1830H290L260 1200C250 900 300 660 540 660Z" fill="#f2fbff"/>')
 +two(eye(365,590,50,px=6)+'<path d="M300 525L440 560" stroke="#160a08" stroke-width="24" stroke-linecap="round"/>')+'<path d="M330 690Q540 590 750 690Q700 790 540 790Q380 790 330 690z" fill="#8f1024" '+K+'/>'+''.join(f'<path d="M{x} {y}l30 62l30-62z" fill="#fff" stroke="#160a08" stroke-width="7"/>' for x,y in[(385,672),(447,656),(510,650),(573,656),(635,672)]),'#1f7fe0','')
def ten():
    s=''
    for p in['M330 1500C200 1560 60 1480 60 1330C60 1230 170 1220 170 1310','M320 1300C160 1300 60 1160 80 1010C95 920 200 940 180 1030','M360 1650C260 1760 110 1780 60 1680','M450 1660C420 1780 330 1800 250 1790']:
        s+=f'<path d="{p}" fill="none" stroke="#160a08" stroke-width="118" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#a04be0" stroke-width="90" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#f0b8ff" stroke-width="26" stroke-dasharray="1 52" stroke-linecap="round"/>'
    return s
G[8]=('#0c7a62',straw(400,'#ffd23f',-14)+umb(700,320,.85),two(ten())+body('M540 430C830 430 910 660 880 900C850 1100 880 1300 850 1500C820 1700 700 1770 540 1770C380 1770 260 1700 230 1500C200 1300 230 1100 200 900C170 660 250 430 540 430Z','#8d35d6','<g fill="#c27bff"><circle cx="330" cy="560" r="30"/><circle cx="410" cy="500" r="20"/><circle cx="760" cy="570" r="26"/><circle cx="690" cy="510" r="16"/></g>')
 +two(eye(385,665,76,px=12)+'<path d="M290 575Q380 540 470 600" '+K+' fill="none"/>'),'#ffb52b','')
G[9]=('#1f3f8f','<g fill="#ffcf9a" opacity=".5"><circle cx="400" cy="330" r="90"/><circle cx="680" cy="310" r="105"/><circle cx="540" cy="260" r="110"/></g><path d="M400 500L330 260L470 370L540 210L620 370L760 250L690 500z" fill="#ff5a1a" '+K+'/><path d="M460 500L440 380L545 300L640 390L620 500z" fill="#ffd23f"/>',
 body('M300 470H780L890 1080L985 1810H95L190 1080Z','#6a3a34','<path d="M200 1240l70 60-30 90M880 1240l-70 60 30 90M190 1560l80 70M890 1560l-80 70" stroke="#3a1a18" stroke-width="18" fill="none"/><path d="M270 440H810V560Q800 640 760 620Q730 600 720 560Q700 520 660 560Q640 600 600 560Q560 530 530 570Q480 640 440 570Q410 530 380 580Q350 680 310 620Q280 570 260 640z" fill="#ff5a1a"/><path d="M95 1810V1700Q200 1650 300 1720T540 1720T780 1720T985 1700V1810z" fill="#2f9a4e"/>')
 +rim(275,530,435,'#ff8a2a')+two('<path d="M330 610L500 690L490 760Q380 800 320 730z" fill="#ffd23f" '+K+'/><circle cx="425" cy="722" r="24" fill="#160a08"/>'),'#ff5a1a','')
EX={0:barn([(205,1560,1),(262,1590,.7),(850,1190,.8)]),1:kelp(225,1800,430)+kelp(868,1800,330,-1)+barn([(840,1470,1),(785,1530,.7),(215,1300,.75)]),3:rope(1625,225,630),4:kelp(150,1650,300),7:barn([(255,1600,.95),(310,1650,.65),(800,1500,.75)])+rope(1730,205,670)}

G[0]=(0,'<path d="M930 1250C1040 1200 1060 900 1000 700S960 380 1050 300" fill="none" stroke="#160a08" stroke-width="66"/><path d="M930 1250C1040 1200 1060 900 1000 700S960 380 1050 300" fill="none" stroke="#e8402f" stroke-width="44"/>'+straw(690,'#ff4f6d')+umb(390,300,.85)+flower(560,410,.6),
 two('<rect x="70" y="960" width="110" height="250" rx="40" fill="#b8742a" '+K+'/><path d="M95 1010h50M95 1060h50M95 1110h50M95 1160h50" stroke="#160a08" stroke-width="12"/>')
 +body('M540 430C850 430 950 700 940 1080C935 1350 880 1500 860 1590H930L960 1810H120L150 1590H220C200 1500 145 1350 140 1080C130 700 230 430 540 430Z','#e0a23a','<path d="M100 1600H980" stroke="#6b3509" stroke-width="30"/>')
 +''.join(f'<circle cx="{x}" cy="1700" r="26" fill="#ffe08a" {K}/>' for x in range(210,900,132))
 +'<circle cx="540" cy="650" r="98" fill="#b8742a" '+K+'/><circle cx="540" cy="650" r="66" fill="#0f5f9c" '+K+'/><path d="M478 650H602M540 588V712" stroke="#ffd27a" stroke-width="16"/>','#ff5a3c',
 '<path d="M50 40H350V580H50z" fill="#1c9ad6"/><path d="M50 420q50-40 100 0t100 0 100 0V590H50z" fill="#0f6fb0"/><path d="M262 300L335 245V365z" fill="#ffe14a" stroke="#160a08" stroke-width="10"/><ellipse cx="195" cy="305" rx="88" ry="78" fill="#ff5fc0" stroke="#160a08" stroke-width="12"/><circle cx="205" cy="270" r="11" fill="#ffe14a"/><circle cx="235" cy="305" r="11" fill="#ffe14a"/><circle cx="205" cy="340" r="11" fill="#ffe14a"/><circle cx="155" cy="292" r="20" fill="#fff" stroke="#160a08" stroke-width="7"/><circle cx="152" cy="294" r="9" fill="#160a08"/><g fill="none" stroke="#d8f6ff" stroke-width="9"><circle cx="120" cy="190" r="18"/><circle cx="155" cy="135" r="12"/><circle cx="110" cy="110" r="8"/></g>')
def sword(): return '<g transform="translate(540,1130) rotate(38)"><path d="M-30 -720Q40-300 30 520H-30Q-10-200-30-720z" fill="#dfe8ee" '+K+'/><path d="M-90 500H90V545H-90z" fill="#ffc22e" '+K+'/><rect x="-26" y="545" width="52" height="150" rx="20" fill="#7a2a1a" '+K+'/></g>'
sk=G[3]
G[3]=(0,two(sword()),
 body('M540 430C880 430 960 640 940 900C930 1080 880 1220 850 1320V1810H230V1320C200 1220 150 1080 140 900C120 640 200 430 540 430Z','#e9d6a8','<rect x="225" y="1645" width="630" height="180" fill="#fffaf0"/>'+''.join(f'<rect x="{x}" y="1650" width="82" height="118" rx="22" fill="{c}" stroke="#160a08" stroke-width="11"/>' for x,c in zip(range(240,840,86),['#fffaf0','#fffaf0','#ffc22e','#fffaf0','#fffaf0','#fffaf0','#fffaf0'])))
 +two('<path d="M250 640Q360 570 470 650Q470 790 350 790Q240 780 250 640z" fill="#1d0d14" '+K+'/>')+'<circle cx="360" cy="705" r="44" fill="#ff5a1a"/><circle cx="360" cy="705" r="20" fill="#ffe27a"/><circle cx="720" cy="705" r="44" fill="#ff5a1a"/><circle cx="720" cy="705" r="20" fill="#ffe27a"/>'
 +'<path d="M60 620Q170 540 200 430Q250 300 400 330Q540 230 680 330Q830 300 880 430Q910 540 1020 620Q800 560 540 590Q280 560 60 620z" fill="#2a2140" '+K+'/><path d="M100 592Q300 525 540 552Q780 525 980 592" fill="none" stroke="#ffc22e" stroke-width="20"/>'+flower(540,435,.62)
 +'<path d="M860 430Q900 250 1040 230Q1010 380 880 470z" fill="#17a38b" '+K+'/>','#e23b2e','')
G[4]=(0,straw(800,'#2fe0c0',20),
 two('<path d="M185 880Q60 820 60 960Q70 1100 190 1110z" fill="#6a9a6a" '+K+'/>')+body('M230 540H850C940 700 960 1000 925 1250C900 1500 850 1660 770 1810H310C230 1660 180 1500 155 1250C120 1000 140 700 230 540Z','#7fb07a')
 +'<path d="M215 560l20 170 45-110 40 90 60-130zM865 560l-20 190 -50-120 -45 70 -50-120z" fill="#3a2a4a" '+K+'/>'
 +eye(395,712,84,iris='#c22a2a',px=16,py=8)+'<path d="M325 660q20 14 30 34M330 745q18-10 34-8" stroke="#e23b2e" stroke-width="8" fill="none"/>'
 +'<circle cx="760" cy="712" r="62" fill="#fff6d8" '+K+'/><circle cx="752" cy="730" r="22" fill="#c22a2a"/><path d="M694 716A66 66 0 0 1 826 716z" fill="#5c8a5c" '+K+'/>'
 +'<path d="M280 560C290 380 380 300 540 300C700 300 790 380 800 560z" fill="#f0c766" '+K+'/><path d="M300 440H775M340 370H735" stroke="#b8822e" stroke-width="10"/><path d="M283 500H797V565H283z" fill="#e8352f" '+K+'/><path d="M30 580Q540 480 1050 580Q1010 640 880 640L850 610 800 645 740 620Q540 600 340 625L200 640Q70 650 30 580z" fill="#ffdb7d" '+K+'/>'+flower(720,515,.62)
 +'<path d="M330 1665Q540 1800 750 1665Q730 1790 540 1790Q350 1790 330 1665z" fill="#2a1030" '+K+'/><path d="M400 1707l12 50 40-2 4-30zM590 1733l6 34 44-8 6-42z" fill="#fff6d8" stroke="#160a08" stroke-width="7"/>','#ff5fa0','')
G[6]=(0,straw(760,'#ffd23f',18),
 two('<path d="M330 520Q190 520 185 400Q250 310 355 430z" fill="#9a8cf0" '+K+'/><path d="M300 480Q235 470 235 410Q275 380 320 445z" fill="#ff9ec4"/>')
 +body('M540 420C760 420 850 520 880 690C1000 880 1020 1300 960 1560C930 1700 880 1770 840 1810H240C200 1770 150 1700 120 1560C60 1300 80 880 200 690C230 520 320 420 540 420Z','#9a8cf0','<ellipse cx="540" cy="1330" rx="330" ry="470" fill="#ffd0e0" opacity=".85"/>')
 +two(eye(375,545,64,px=12,py=6))+'<ellipse cx="540" cy="700" rx="345" ry="122" fill="#b9aeff" '+K+'/>'+two('<ellipse cx="430" cy="655" rx="36" ry="25" fill="#4a2a80"/><rect x="255" y="722" width="56" height="78" rx="18" fill="#fff6e2" '+K+'/>')+'<path d="M215 715Q540 800 865 715" fill="none" '+K+'/>'
 +'<ellipse cx="545" cy="452" rx="150" ry="36" fill="#2fbf78" '+K+'/>'+flower(560,405,.62)
 +two('<path d="M210 1810a100 92 0 0 1 200 0z" fill="#8474e0" '+K+'/><path d="M262 1800v-28M310 1800v-34M358 1800v-28" stroke="#fff6e2" stroke-width="20" stroke-linecap="round"/>'),'#ff8a2a','')
EX.pop(0,0);EX.pop(4,0)
POST={6:two('<path d="M95 1190Q80 1080 190 1070Q300 1080 290 1180Q270 1270 180 1270Q110 1260 95 1190z" fill="#9a8cf0" '+K+'/><path d="M225 1120l40-6M232 1165h44M222 1210l38 8" stroke="#fff6e2" stroke-width="18" stroke-linecap="round"/>')}
# palettes: sky ray A, ray B, sun, sea
PAL=[('#ff7a59','#ff9a5c','#ffd76a','#0fa3b1'),('#ff5f8a','#ff8a6a','#ffd23f','#1488c8'),('#12b5b0','#3fd0b8','#fff09a','#1277b8'),('#8a3fd1','#b04fd8','#ff8fc0','#0fa3b1'),
('#ff6a3c','#ff9440','#ffe066','#7a3fc8'),('#e0408f','#f5659a','#ffb0a0','#1488c8'),('#ff9a2e','#ffb648','#fff09a','#0fa3b1'),('#ff6f6f','#ff9470','#ffe27a','#0f8f8a'),('#19b8a0','#46d2a8','#ffe27a','#1277b8'),('#1aa0d8','#44bce4','#ffd0e0','#7a3fc8')]
def palm(f):
    g='translate(1080,0) scale(-1,1)' if f else ''
    return f'<g transform="{g}"><path d="M-20 1560Q70 1150 40 640" fill="none" stroke="#3a1748" stroke-width="42"/>'+''.join(f'<path transform="translate(40,640) rotate({a})" d="M0 0Q{l*.5} -90 {l} 40Q{l*.8} 20 {l*.72} 60Q{l*.6} 10 {l*.5} 46Q{l*.36} 0 {l*.25} 30z" fill="#3a1748"/>' for a,l in[(-75,250),(-35,300),(5,300),(45,260),(115,260),(165,240),(215,240)])+'</g>'
def scene(d):
    a,b,sun,sea=('#ee3f86','#ff6d92','#ffd84a','#0fb0b8');rays=''
    for i in range(0,36,2):
        t,u=math.radians(i*10),math.radians(i*10+10)
        rays+=f'<path d="M540 1000L{540+1500*math.cos(t):.0f} {1000+1500*math.sin(t):.0f}L{540+1500*math.cos(u):.0f} {1000+1500*math.sin(u):.0f}z" fill="{b}"/>'
    waves=''.join(f'<path d="M{-60+(k%2)*60} {y}'+'q30-22 60 0t60 0'*10+f'" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="9"/>' for k,y in enumerate(range(1420,1700,62)))
    bam=''.join(f'<rect x="{x}" y="1765" width="104" height="170" rx="16" fill="url(#bam2)" stroke="#5a2a08" stroke-width="8"/><rect x="{x-3}" y="1850" width="110" height="18" rx="9" fill="#a8641a" stroke="#5a2a08" stroke-width="5"/>' for x in range(-20,1080,108))
    return f'<rect width="1080" height="1920" fill="{a}"/>{rays}<circle cx="540" cy="1000" r="560" fill="{sun}" opacity=".45"/><circle cx="540" cy="1000" r="500" fill="{sun}"/><rect y="1370" width="1080" height="420" fill="{sea}"/>{waves}{palm(0)}{palm(1)}{bam}<rect x="-10" y="1735" width="1100" height="62" rx="20" fill="#c9702c" stroke="#5a2a08" stroke-width="9"/><path d="M0 1752H1080" stroke="#ffb868" stroke-width="9"/>'
def svg(d):
    glow,garn,m,r,inn=G[d]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><defs>
<linearGradient id="bam2"><stop stop-color="#b8782a"/><stop offset=".3" stop-color="#ffe794"/><stop offset="1" stop-color="#c98a2b"/></linearGradient>
<linearGradient id="cream" gradientUnits="userSpaceOnUse" x1="0" y1="-60" x2="0" y2="680"><stop stop-color="#fffbe6"/><stop offset="1" stop-color="#ffdf8c"/></linearGradient>
<linearGradient id="shade"><stop offset=".1" stop-color="#000" stop-opacity=".22"/><stop offset=".24" stop-color="#fff" stop-opacity=".28"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/><stop offset=".65" stop-color="#000" stop-opacity="0"/><stop offset=".92" stop-color="#000" stop-opacity=".42"/></linearGradient>
<filter id="speck" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="5"/><feColorMatrix values="0 0 0 0 .08  0 0 0 0 .04  0 0 0 0 .02  0 5 0 0 -2.9"/><feComponentTransfer><feFuncA type="linear" slope=".24"/></feComponentTransfer></filter>
<linearGradient id="bs" x2="0" y2="1"><stop stop-color="#b8ec6a"/><stop offset=".45" stop-color="#5fa83a"/><stop offset="1" stop-color="#6b3a14"/></linearGradient><linearGradient id="wood" x2="0" y2="1"><stop stop-color="#9a5422"/><stop offset="1" stop-color="#4a210b"/></linearGradient></defs>
{scene(d)}<g transform="translate(0,-105)">{thatch()}</g><ellipse cx="540" cy="1812" rx="430" ry="34" opacity=".35"/>{garn}{m}{EX.get(d,'')}{num(d,r,inn)}{POST.get(d,'')}</svg>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1920))
        for d in range(10):
            await g.set_content('<style>*{margin:0}svg{display:block}</style>'+svg(d));await g.screenshot(path=f'mugs/tiki-mug-{d}.png')
        await b.close()
asyncio.run(main())
