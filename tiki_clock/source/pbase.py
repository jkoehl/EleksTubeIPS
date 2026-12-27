import itertools
_o=open('octo.py').read(); exec(_o[:_o.index('w=world()')])
_p=open('parade.py').read(); exec(_p[_p.index('NF=76'):_p.index('def frame(i)')])
import sys
_b=scene(0);ip=_b.index('<g transform=""><path d="M-20');ib=_b.index('<rect x="-20" y="1765"');iw=_b.index('<path d="M-60 1420')
SKY,PALMS,BAR=_b[:iw],_b[ip:ib],_b[ib:]
TH=f'<g transform="translate(0,-105)">{thatch()}</g>'
def waves(t,k0=4,op=.65): return ''.join(f'<path d="M{-240+(k%2)*60+120*((k0*t)%1):.1f} {y}'+'q30-24 60 0t60 0'*13+f'" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="12"/>' for k,y in enumerate(range(1420,1700,62)))
def render(name,f,vw=1080,vh=1920,sc=.5,trans=False):
    async def go():
        async with async_playwright() as p:
            b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=vw,height=vh),device_scale_factor=sc)
            for i in range(NF):
                await g.set_content('<style>*{margin:0;background:transparent}svg{display:block}</style>'+defs+f(i)+'</svg>');await g.screenshot(path=f'seq/{name}/{i:03d}.png',omit_background=trans)
            await b.close()
    asyncio.run(go())
