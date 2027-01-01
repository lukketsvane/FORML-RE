"""How much copying could hide? People stand at their real sites with their real numbers of limbs. A share c of them takes the form of an earlier figure at the same site with as many limbs, the rest follow the count. How often do two clear figures then share a form, on one site and on different continents? Set beside what is found (near2.json)."""
import sys,json;sys.path.insert(0,'work')
from near import *
from joblib import Parallel,delayed
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['sk']=E.source.astype(str)+'|'+E.site.astype(str);E['sid']=pd.factorize(E.sk)[0];n=E.sid.max()+1;out={}
q=E[E.catalogue=='anthropomorph'].reset_index(drop=True);pick=((q.mclass=='anthropomorph')&(q['c1.0']==q.cub_t33)).to_numpy();grp=q.groupby(['sk','k_t33']).indices;C=q[pick];wk=C.k_t33.value_counts(normalize=True).to_dict();law_=100*sum(wk.get(k,0)*(LAW[k]**2).sum() for k in KS);r0=100*rates(table(C),np.ones(n),wk);print(len(q),'people in the catalogue,',pick.sum(),'clear and borne out; count %.1f; found'%law_,np.round(r0,1),'site minus other continent %.1f'%(r0[0]-r0[3]))
def run(c,seed):
    rng=np.random.default_rng(seed);f=np.empty(len(q),int)
    for (s,k),ix in grp.items():
        ix=rng.permutation(ix);f[ix]=rng.choice(len(LAW[k]),size=len(ix),p=LAW[k])
        if c and len(ix)>1:
            for j in range(1,len(ix)):
                if rng.random()<c: f[ix[j]]=f[ix[rng.integers(j)]]
    return 100*rates(table(q.assign(cub_t33=f.astype(str))[pick]),np.ones(n),wk)
for c in (0,.1,.2,.3,.4,.5,.7):
    R=np.array(Parallel(4)(delayed(run)(c,1000+i) for i in range(400)));g=R[:,0]-R[:,3]
    if c==0: line=np.percentile(R[:,0],95)
    out[str(c)]=dict(seen=float((R[:,0]>line).mean()),site=float(R[:,0].mean()),site_sd=float(R[:,0].std()),over_count=float(R[:,0].mean()-law_),gap=float(g.mean()),gap_sd=float(g.std()),below_found=float((R[:,0]<=r0[0]).mean()),gap_below_found=float((g<=r0[0]-r0[3]).mean()));print(c,{a:round(v,2) for a,v in out[str(c)].items()},flush=True)
out['found']=dict(site=float(r0[0]),other=float(r0[3]),count=float(law_));json.dump(out,open('work/copying.json','w'),indent=1)
