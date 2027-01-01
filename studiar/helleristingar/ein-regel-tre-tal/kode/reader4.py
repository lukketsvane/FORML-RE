"""What the reading does to w: drawings grown by the law itself. w asked, w of the forms drawn, w read from the clear and the strict ones."""
import sys,json,pickle,glob;sys.path.insert(0,'work')
from data import *
r=np.random.default_rng(36)
C=pd.DataFrame([x for f in sorted(glob.glob('work/drawn_*.pkl')) for x in pickle.load(open(f,'rb'))],columns=['w','k','true','k_t33','cub_t33','c1.0','c1.5','c2.0','maxr','asked'])
C['clear']=C['c1.0']==C.cub_t33;C['strict']=C['c1.5']==C.cub_t33;C['fr']=C.cub_t33.map(FIX).fillna(-1).astype(int);C['ft']=C.true.map(FIX).fillna(-1).astype(int);C.loc[~C.k_t33.between(6,12),'fr']=-1;C.loc[~C.k.between(6,12),'ft']=-1
cnt=lambda s:np.bincount(s[s>=0],minlength=NF).astype(float)
def boot(q,B=600):
    a=q.ft.to_numpy();c=np.where(q.clear,q.fr,-1);s=np.where(q.strict,q.fr,-1);l=q.fr.to_numpy();dc=np.where(q.clear,q.ft,-1);i=r.integers(len(q),size=(B,len(q)));f=lambda z:fitw(np.stack([cnt(z[j]) for j in i]))[0]
    return {n:f(z) for n,z in (('drawn',a),('clear',c),('strict',s),('all',l),('dclear',dc))}
if __name__=='__main__':
    R={};print('drawings',len(C));lo=lambda x:'[%.3f-%.3f]'%tuple(np.percentile(x,[2.5,97.5]))
    for w in sorted(C.w.unique()):
        q=C[C.w==w].reset_index(drop=True);b=boot(q);p=dict(drawn=cnt(q.ft),clear=cnt(q.fr[q.clear]),strict=cnt(q.fr[q.strict]),all=cnt(q.fr),dclear=cnt(q.ft[q.clear]));e={n:float(fitw(o)[0][0]) for n,o in p.items()};six=q[(q.k==6)];r6=six.true==forms(6,True)[0 if npairs(6)[0]==2 else 1]
        R[w]=dict(e,n=len(q),nclear=int(p['clear'].sum()),lim={n:[float(v) for v in np.percentile(x,[2.5,97.5])] for n,x in b.items()},boot_drawn=b['drawn'].tolist(),boot_clear=b['clear'].tolist(),boot_strict=b['strict'].tolist())
        print(f"asked {w:5.3f} n {len(q):4d} clear and 6-12: {int(p['clear'].sum()):4d} ({q.clear.mean():.2f}) | drawn {e['drawn']:.3f} {lo(b['drawn'])} | clear, as drawn {e['dclear']:.3f} | read: clear {e['clear']:.3f} {lo(b['clear'])} strict {e['strict']:.3f} {lo(b['strict'])} all {e['all']:.3f} | read/drawn {e['clear']/max(e['drawn'],1e-3):.2f} {lo(b['clear']/np.maximum(b['drawn'],1e-3))} | six limbs, clear: rows {six.clear[r6].mean():.2f} three pairs {six.clear[~r6].mean() if (~r6).any() else float('nan'):.2f}")
    json.dump({str(k):v for k,v in R.items()},open('work/reader4.json','w'))
