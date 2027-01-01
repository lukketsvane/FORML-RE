"""Signs drawn by designers, read like the rock figures: Egyptian hieroglyphs in a modern type face, and sets of icons for maps, phones and games.
One icon for each first word of the names in a set (the shortest name), no outline, negative or numbered variants, and no two with nearly the same silhouette."""
import sys,json,glob,os,io;sys.path.insert(0,'work')
import numpy as np,cv2,pandas as pd,resvg_py
from others import fitbox
from final import measure,TAU
from cubic import reading
from core import code
from joblib import Parallel,delayed
SRC=os.environ.get('SIGNS','icons')
ICONIFY=dict(maki='maki-1.2.6',temaki='temaki-1.2.7',health='healthicons-1.2.19',games='game-icons-1.2.4',emoji='fluent-emoji-high-contrast-1.2.6')
VARIANT=('outline','negative','11','24px','off','variant','thin','light','bold','duotone','fill')
def one_per_word(names,sep='-'):
    best={}
    for n in sorted(names,key=lambda n:(len(n),n)):
        w=n.split(sep)
        if any(x in VARIANT for x in w): continue
        best.setdefault(w[0],n)
    return sorted(best.values())
def iconify(s):
    d=json.load(open(f'{SRC}/{ICONIFY[s]}/package/icons.json'));W,H=d.get('width',16),d.get('height',16)
    for n in one_per_word(d['icons']):
        i=d['icons'][n];yield n,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{i.get("left",0)} {i.get("top",0)} {i.get("width",W)} {i.get("height",H)}">{i["body"]}</svg>'
def mdi():
    F={os.path.basename(f)[:-4]:f for f in glob.glob(f'{SRC}/svg-7.4.47/package/svg/*.svg')}
    for n in one_per_word(F): yield n,open(F[n]).read()
def hiero():
    from fontTools.ttLib import TTFont;from fontTools.pens.svgPathPen import SVGPathPen;from fontTools.pens.boundsPen import BoundsPen
    f=TTFont(glob.glob(f'{SRC}/noto-sans-egyptian-hieroglyphs-*/package/files/*-egyptian-hieroglyphs-400-normal.woff')[0]);g=f.getGlyphSet();m=f.getBestCmap()
    for u in sorted(m):
        if not 0x13000<=u<=0x1342F: continue
        p=SVGPathPen(g);b=BoundsPen(g);g[m[u]].draw(p);g[m[u]].draw(b)
        if b.bounds is None: continue
        x0,y0,x1,y1=b.bounds;yield f'{u:05X}',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {-y1} {x1-x0} {y1-y0}"><path transform="scale(1,-1)" d="{p.getCommands()}"/></svg>'
SETS=dict(maki=lambda:iconify('maki'),temaki=lambda:iconify('temaki'),health=lambda:iconify('health'),games=lambda:iconify('games'),emoji=lambda:iconify('emoji'),mdi=mdi,hiero=hiero)
def mask(svg,px=1024):
    try: im=cv2.imdecode(np.frombuffer(bytes(resvg_py.svg_to_bytes(svg_string=svg,width=px)),np.uint8),cv2.IMREAD_UNCHANGED)
    except Exception: return None
    if im is None or im.ndim<3 or im.shape[2]<4: return None
    m=im[...,3]>127;return fitbox(m) if m.sum()>=30 else None
def read(name,svg):
    m=mask(svg)
    if m is None: return None
    try: r=measure(m,lims=False)
    except Exception: return None
    q=r['m'][TAU];c,_,_,sp=reading(q['N'],q['E'],np.random.default_rng(1)) if q['k'] else ('.',0,0,0);t=cv2.resize(m,(24,24),interpolation=cv2.INTER_AREA)*1.;return dict(name=name,share=r['share'],holes=r['holes'],k_t33=q['k'],cub_t33=c,**{f'c{l}':code(q['N'],q['E'],l) if q['k'] else '.' for l in (1.,1.5,2.)}),t
def table(s,pr=4):
    R=[x for x in Parallel(pr,batch_size=20)(delayed(read)(n,v) for n,v in SETS[s]()) if x];keep=[];T=[]
    for r,t in R:
        if any(np.minimum(t,u).sum()/max(np.maximum(t,u).sum(),1e-9)>.95 for u in T): continue
        keep.append(r);T.append(t)
    return pd.DataFrame(keep).assign(set=s)
if __name__=='__main__':
    for s in sys.argv[1:]: t=table(s);t.to_parquet(f'work/s_{s}.parquet');print(s,len(t),'one piece',int((t.share>=.8).sum()),'4-12 limbs',int(((t.share>=.8)&t.k_t33.between(4,12)).sum()),'6-12',int(((t.share>=.8)&t.k_t33.between(6,12)).sum()),flush=True)
