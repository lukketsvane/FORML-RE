"""What the looks into the database share: the figures with their readings, the limbs, and the 3,625 drawings of Nordic rocks with every figure in its place."""
import sys,json,hashlib,os;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from draw import paths,compound,PathPatch,INK,MID,PALE,HAIR,page,canvas,figure,soft,outline,area
from geom import polys
from weight import PAIR,IX
def inpairs(d):
    """how many pairs of limbs share a joint, for figures with 4 to 12 limbs"""
    return pd.Series([float(PAIR[int(k)][IX[int(k)][c]]) if k==k and 4<=k<=12 and c in IX[int(k)] else np.nan for k,c in zip(d.k,d.form)],index=d.index)
ATLAS='/home/user/petroglyf.iverfinne.no/website/atlas/'
def half(s): return int(hashlib.md5(('the rocks, '+str(s)).encode()).hexdigest(),16)%2
def figures():
    """one line a figure: k limbs, form (with the joints read as they lie), pairs, row, clear (no joint in doubt), kind by the checked names, half by site"""
    d=pd.read_parquet('work/D.parquet');d['k']=d.k_t33;d['form']=d.cub_t33;d['pairs']=inpairs(d);d['row']=d.pairs==2;d['clear']=(d['c1.0']==d.cub_t33)&(d.split_t33==0);d['solid']=(d.share>=.97)&(d.ink/d.area>=.95)&(d.holes<=1)&(d.rough<1.12);d['half2']=d.site.map(half);return d
def twice(d):
    """491 drawings were traced twice, once by the old program (hr_) and once anew (fg_ .. new). True for the figures of the tracing that is left out: the old one, unless the new one has fewer than half as many figures as the old has usable ones"""
    h=d.id.str.extract(r'^(?:hr|fg)_([0-9a-f]{12})_')[0];n=d.id.str.contains('_new');u=pd.read_parquet('work/everything.parquet',columns=['id','ok']) if os.path.exists('work/everything.parquet') else d;v=u.id.str.extract(r'^(?:hr|fg)_([0-9a-f]{12})_')[0];m=u.id.str.contains('_new')
    a=v[m].value_counts();b=v[~m&u.ok].value_counts().reindex(a.index).fillna(0);new=set(a.index[a>=b/2]);old=set(a.index)-new;return (~n&h.isin(new))|(n&h.isin(old))
def scenes():
    """one line a figure in a drawing of a rock: its scene, its box x0,y0,x1,y1 and its outline (path, scale a, shift tx,ty) in the pixels of the drawing (y down). Kept in work/scenes.parquet"""
    f='work/scenes.parquet'
    if os.path.exists(f): d=pd.read_parquet(f);return d[~twice(d)].reset_index(drop=True)
    T=[t for j in range(29) for t in json.load(open(ATLAS+f'thumbs-{j}.json'))];x=json.load(open(ATLAS+'scenes.json'))['scenes'];A=json.load(open(ATLAS+'figures.json'));o=[]
    for s in x:
        for (j,a,tx,ty),fid in zip(s['members'],s['figure_ids']):
            P=polys(T[j])
            if not P or A['rows'][j][17]!=fid: continue
            q=np.vstack(P);lo,hi=q.min(0)*a+[tx,ty],q.max(0)*a+[tx,ty];o.append((s['id'][6:18],s['source_id'],s['site'],s['country'],s['width'],s['height'],s['legacy_crop_cap'],fid,A['motif_classes'][A['rows'][j][7]],*lo,*hi,T[j],a,tx,ty))
    d=pd.DataFrame(o,columns=['scene','source','site','country','W','H','capped','id','name','x0','y0','x1','y1','path','a','tx','ty']);d.to_parquet(f);return d
def placed(path,a,tx,ty):
    """a figure's polygons in the pixels of its drawing, y down"""
    return [p*a+np.array([tx,ty]) for p in polys(path)]
import re
def rock(d):
    """what one half of the rocks is made of: the site in the archives, the plate in the books"""
    a=d.source.str.startswith('archive:')|d.source.str.startswith('shfa');return pd.Series(np.where(a,d.site,d.source+' | '+d.locator.fillna('').str.replace(r',?\s*(motif|figure|fig\.) \d+.*$','',regex=True)),index=d.index)
def everything():
    """figures() and the figures only the atlas has, in one table; column rock, and half2: 0 is the half to look at, 1 the half to leave alone"""
    f='work/everything.parquet'
    if os.path.exists(f):
        q=pd.read_parquet(f);q['pairs']=inpairs(q);q['row']=q.pairs==2;q['twice']=twice(q);q['ok']&=~q.twice;return q
    from base import usable
    d=figures();d['ok']=usable(d)&~d.dup;d['rock']=rock(d);e=pd.read_parquet('work/o_atlas.parquet');e['source']='archive:atlas';e['rock']=e.site;e['dup']=False;e['ok']=(e.share>=.8)&~e.media_type.isin(['rubbing_frottage','rti_3d'])&~e.mclass.isin(['non_motif_artifact','fragment_unreadable'])
    e['k']=e.k_t33;e['form']=e.cub_t33;e['pairs']=inpairs(e);e['row']=e.pairs==2;e['clear']=(e['c1.0']==e.cub_t33)&(e.split_t33==0);e['solid']=(e.share>=.97)&(e.ink/e.area>=.95)&(e.holes<=1)&(e.rough<1.12);e['catalogue']=e.mclass;e['only_atlas']=True;d['only_atlas']=False
    q=pd.concat([d,e.drop(columns=['err'],errors='ignore')],ignore_index=True);q['half2']=q.rock.map(half);q.to_parquet(f);return q
AVOID=set(pd.read_parquet('work/D.parquet',columns=['id','i']).set_index('i').id.reindex([59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956]).dropna())   # hooked crosses, writing, a UN sign, deer that stand as goats: never drawn as examples
def limbs():
    """one line a limb, by the figure's id, in order round the outline: p length beyond the body, w and b breadth, bend, joint (which joint it hangs on), dir the way it points (radians, y down), x,y its tip. Lengths are shares of the longest side of the figure"""
    d=everything();a=pd.read_parquet('work/L.parquet').merge(d.loc[~d.only_atlas,['i','id']],on='i');e=d.loc[d.only_atlas,['j','id']].rename(columns={'j':'i'});b=pd.read_parquet('work/o_atlas_limbs.parquet').merge(e,on='i');return pd.concat([a,b],ignore_index=True).drop(columns='i').sort_values(['id','pos'],ignore_index=True)
_ONCE=[]
def also_atlas():
    """lets draw.py draw the figures only the atlas has"""
    if _ONCE: return
    _ONCE.append(1);P=paths();d=everything();m=set(d.id[d.only_atlas])
    if not m-set(P): return
    F=json.load(open(ATLAS+'figures.json'))['rows']
    for j in range(29):
        for n,t in enumerate(json.load(open(ATLAS+f'thumbs-{j}.json'))):
            f=F[j*1000+n][17]
            if f in m: P[f]=['0 0 100 100',t]
