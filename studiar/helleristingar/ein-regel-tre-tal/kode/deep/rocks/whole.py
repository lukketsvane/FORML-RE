"""Complete rocks: one drawing to a page, every figure in its place. Where the atlas holds two tracings of a drawing both are laid down, and what the first already has is left out of the second."""
import sys;sys.path.insert(0,'deep/rocks')
from common import *
import json
_R=None
def raw(z):
    """all figures of the drawing z (8 letters) from the atlas, both tracings; refuses a drawing of the sealed half"""
    global _R
    if _R is None: _R=(json.load(open(ATLAS+'scenes.json'))['scenes'],[t for j in range(29) for t in json.load(open(ATLAS+f'thumbs-{j}.json'))])
    X,T=_R;H=set(merged(0).draw) if not hasattr(raw,'H') else raw.H;raw.H=H;assert z in H,z+' is not in half 0';o=[]
    for s in X:
        if s['id'].split(':')[1][:8]!=z: continue
        for (j,a,tx,ty),fid in zip(s['members'],s['figure_ids']):
            P=placed(T[j],a,tx,ty)
            if P: o.append(dict(id=fid,path=T[j],a=a,tx=tx,ty=ty,second=s['id'].startswith('cand'),site=s['site']))
    d=pd.DataFrame(o)
    for i,r in d.iterrows(): q=np.vstack(placed(r.path,r.a,r.tx,r.ty));d.loc[i,['x0','y0','x1','y1']]=*q.min(0),*q.max(0)
    return d
def union(z,drop=(),clip=None,R=1600):
    """both tracings laid together. drop: ids (or their ends) that are writing, scale bars, cracks, edges"""
    d=raw(z);d=d[~d.id.map(lambda i:any(i.endswith(u) for u in drop))]
    if clip: d=d[(d.x0>=clip[0])&(d.y0>=clip[1])&(d.x1<=clip[2])&(d.y1<=clip[3])]
    c=R/max(d.x1.max(),d.y1.max());d['ar']=(d.x1-d.x0)*(d.y1-d.y0);seen=np.zeros((R+4,R+4),bool);keep=[]
    from scipy.ndimage import binary_dilation as dil
    for r in d.sort_values(['second','ar'],ascending=[False,False]).itertuples():
        im=np.zeros_like(seen)
        for p in placed(r.path,r.a,r.tx,r.ty):
            if len(p)<3: continue
            m=Image.new('1',(R+4,R+4));ImageDraw.Draw(m).polygon([tuple(v) for v in p*c+1],fill=1,outline=1);im^=np.array(m)
        if (im&seen).sum()<.4*im.sum(): keep.append(r.Index);seen|=dil(im,iterations=2)
    return d.loc[sorted(keep)]

