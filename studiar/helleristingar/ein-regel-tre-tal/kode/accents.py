"""The accent of a rock art: country by country and period by period, the share of rows among clear figures that are not ships or boats. And whether that one number is enough: with it given, are the other shares as the count says, within what a sample of the size can tell?"""
import sys,json;sys.path.insert(0,'work')
from traditions import *
def dist(O,s,rng,B=400):
    v=[off({k:rng.multinomial(int(O[k].sum()),(s@B3[k])/(s@B3[k]).sum()).astype(float) if O[k].sum() else O[k] for k in KK},s) for _ in range(B)];return float(np.mean(v)),float(np.percentile(v,95))
def one(q,seed=1,B=1000):
    q=q.reset_index(drop=True);O=tab(q);w=w2(O);r=np.random.default_rng(seed);g=list(q.groupby('by').indices.values());b=[w2(tab(q.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])]),150) for _ in range(B)];s=np.array([0,1-w,w]);c=np.array([0,1.,0]);m,h=dist(O,s,r);mc,hc=dist(O,c,r);return dict(n=len(q),sites=len(g),w=w,lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),off=off(O,s),chance=m,chance95=h,off_count=off(O,c),chance_count=mc,chance_count95=hc,kinds=q.mclass.value_counts().head(3).to_dict(),places=q.site.astype(str).value_counts().head(3).to_dict(),painted=float((q.technique=='painting').mean()))
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=A[(A['c1.0']==A.cub_t33)&(A.family!='vessel')]
    G=E.groupby(['country','period']).filter(lambda q:len(q)>=60 and q.by.nunique()>=10);K=list(G.groupby(['country','period']).groups);R=dict(zip(['|'.join(k) for k in K],Parallel(4)(delayed(one)(G[(G.country==c)&(G.period==p)]) for c,p in K)))
    for p,r in sorted(R.items(),key=lambda x:x[1]['w']): print(f"{p[:52]:52s} n {r['n']:4d}/{r['sites']:3d} rows {100*r['w']:3.0f} [{100*r['lo']:.0f}-{100*r['hi']:.0f}]  off {r['off']:4.1f} (mean {r['chance']:.1f}, 95% {r['chance95']:.1f}) {'ok ' if r['off']<=r['chance95'] else 'OUT'} off the count {r['off_count']:4.1f} ({r['chance_count95']:.1f}) {'ok ' if r['off_count']<=r['chance_count95'] else 'OUT'} {r['kinds']} {r['places']} painted {r['painted']:.2f}")
    print('traditions',len(R),'figures',sum(r['n'] for r in R.values()),'of',len(E),' within chance with one number',sum(r['off']<=r['chance95'] for r in R.values()),' within chance by the count alone',sum(r['off_count']<=r['chance_count95'] for r in R.values()))
    json.dump(R,open('work/accents.json','w'),indent=1,default=float)
