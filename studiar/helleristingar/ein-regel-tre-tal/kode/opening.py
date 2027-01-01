"""The opening number: six-limbed figures that the catalogue and the readers both call people."""
import sys,json;sys.path.insert(0,'work')
from base import *
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&(D.k_t33==6)].copy();F=forms(6,True);one=F[int(np.argmax(LAW[6]))];A['line']=A.cub_t33==one;A['clear']=A['c1.0']==A.cub_t33;A['by']=A.source.astype(str)+'|'+A.site.astype(str);R={}
def wil(h,n): p=h/n;z=1.96;d=1+z*z/n;c=(p+z*z/2/n)/d;e=z*(p*(1-p)/n+z*z/4/n/n)**.5/d;return 100*(c-e),100*(c+e)
def show(n,q): h=int(q.line.sum());R[n]=dict(n=len(q),line=h,share=100*h/len(q),sites=int(q.by.nunique()),places=int(q.site.nunique()),countries=int(q.country.nunique()));print(f"{n:42s} {h} of {len(q)} = {100*h/len(q):.2f}  [{wil(h,len(q))[0]:.1f}-{wil(h,len(q))[1]:.1f}] sites {q.by.nunique()} ({q.site.nunique()}) countries {q.country.nunique()}")
P=A[A.mclass=='anthropomorph'];C0=A[A.catalogue=='anthropomorph']
show('catalogue alone',C0);show('checked',P);show('checked, clear',P[P.clear]);show('checked, not clear',P[~P.clear]);show('name fell',C0[C0.mclass!='anthropomorph'])
for c,g in P.groupby('continent'): show('  '+c,g)
print(P.country.value_counts().to_dict());print('painted share',(P.technique=='painting').mean().round(2));P2=P[P.country!='NA'];show('outside Namibia',P2);show('outside Namibia, clear',P2[P2.clear]);show('Namibia',P[P.country=='NA'])
print('the runner 59335:',D.set_index('i').loc[59335][['id','k_t33','mclass','seen','site']].to_dict())
json.dump(R,open('work/opening.json','w'),indent=1)
