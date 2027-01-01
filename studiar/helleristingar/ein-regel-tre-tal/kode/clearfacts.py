"""Everything the paper claims, asked of clear figures only (another joint within one half-breadth, or four pixels, counts as doubt)."""
import sys,json;sys.path.insert(0,'work')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from clearcurve import *
from openjoints3 import rows
o={};C=E[(E['c1.0']==E.cub_t33)&E.k_t33.between(4,12)].reset_index(drop=True);X=C[C.k_t33.between(6,12)].reset_index(drop=True);O=tab(X);N={k:int(v.sum()) for k,v in O.items()}
f=sum(int((O[k]>0).sum()) for k in O);w=fit1(lambda w:loglik(O,rows(w)),0.,.98,50);rng=np.random.default_rng(3)
sim=lambda P:[sum(int((rng.multinomial(N[k],P[k]/P[k].sum())>0).sum()) for k in N) for _ in range(2000)]
a,b=sim(LAW),sim(rows(w));o['forms with a clear figure, 6-12']=dict(found=f,of=80,count=[float(np.mean(a)),*map(float,np.percentile(a,[2.5,97.5]))],with_rows=[float(np.mean(b)),*map(float,np.percentile(b,[2.5,97.5]))],n=len(X),rows=float(w),score=float(explained(O,LAW)),score_rows=float(explained(O,rows(w))))
S=E[(E['c1.5']==E.cub_t33)&E.k_t33.between(6,12)];Os=tab(S);o['strict']=dict(n=len(S),found=sum(int((Os[k]>0).sum()) for k in Os))
o['clear, 4 and 5 limbs']=[int((C.k_t33==4).sum()),int((C.k_t33==5).sum())]
# where are the clear figures
for g in ('continent','technique','family'): o['clear by '+g]=X[g].value_counts().to_dict()
o['clear sites countries sources']=[int(X.site.nunique()),int(X.country.nunique()),int(X.source.nunique())]
one={k:forms(k,True)[O1[k]] for k in O1}
def curve(q):
    r={}
    for k in range(6,13):
        z=q[q.k_t33==k]
        if len(z)>=10: h=int((z.cub_t33==one[k]).sum());r[k]=[len(z),h,round(100*h/len(z),1)]
    return r
M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8]
for n,q in (('mammals',M[M.set.str.contains('mammal')]),('other animals',M[~M.set.str.contains('mammal|plant')]),('plants',M[M.set.str.contains('plant')]),('chairs',pd.read_parquet('work/o_chairs_open.parquet'))):
    c=q[q['c1.0']==q.cub_t33];o[n+' clear']=dict(n=int(c.k_t33.between(6,12).sum()),of=int(q.k_t33.between(6,12).sum()),curve=curve(c),read=curve(q))
G=grow(1e-6,12);o['one line: count']={k:round(100*float(LAW[k][O1[k]]),1) for k in range(6,13)};o['one line: ends only']={k:round(100*float(G[k][O1[k]]),1) for k in range(6,13)}
# six-limbed people, clear, by continent
P=C[(C.mclass=='anthropomorph')&(C.k_t33==6)];o['clear six-limbed people by continent']={c:[len(g),int((g.cub_t33==one[6]).sum())] for c,g in P.groupby('continent')}
for k,v in o.items(): print(k,':',json.dumps(v))
json.dump(o,open('work/clearfacts.json','w'),indent=1)
