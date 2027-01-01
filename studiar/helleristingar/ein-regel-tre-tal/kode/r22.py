"""Questions about what the figure shows, told the number of limbs: interval. And the ratio of the two shares saved."""
import sys;sys.path.insert(0,'work')
from eng import *
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)];S=C[C.mclass.isin(KIND10)].reset_index(drop=True);d=Data(S,sp,'mclass');rng=np.random.default_rng(0);R=3;a={n:np.zeros(d.n) for n in ('T0','T1','g0','g1')};nn=np.zeros(d.n)
for r in range(R):
    fo=folds(d.places,10,rng);N=d.table(fo,10);o,_=crossval(N,L);qg=sp.norm(o['all five mixed'][1]);tot=N.sum(0);fi=fo[d.p]
    for f in range(10):
        tr=tot-N[f];nk=tr@sp.M.T;pg=(nk.sum(1)+.5)/(nk.sum()+5);pk=(nk+30*pg[:,None])/(nk.sum(0)+30);J=pk[:,sp.kof]*qg[f];m=J.sum(0);i=fi==f;c=d.f[i];g=d.g[i]
        a['T0'][i]-=np.log2(m[c])/R;a['T1'][i]-=np.log2(qg[f][g,c])/R;a['g0'][i]-=np.log2(pk[g,sp.kof[c]])/R;a['g1'][i]-=np.log2(J[g,c]/m[c])/R;nn[i]-=np.log2(pg[g])/R
W=np.random.default_rng(1).multinomial(d.P,np.full(d.P,1/d.P),size=2000).astype(float);s=lambda z:W@sumby(d.p,d.P,z);n=W@np.bincount(d.p,minlength=d.P);ci=lambda x:'[%.1f to %.1f]'%tuple(np.percentile(x,[2.5,97.5]))
print('per 100 figures: form %.1f %s, saved %.1f %s = %.1f of 100 %s | kind, number of limbs known %.1f %s, saved %.1f %s = %.1f of 100 %s | kind, number not known %.1f'%(100*a['T0'].mean(),ci(100*s(a['T0'])/n),100*(a['T0']-a['T1']).mean(),ci(100*s(a['T0']-a['T1'])/n),100*(1-a['T1'].mean()/a['T0'].mean()),ci(100*(1-s(a['T1'])/s(a['T0']))),100*a['g0'].mean(),ci(100*s(a['g0'])/n),100*(a['g0']-a['g1']).mean(),ci(100*s(a['g0']-a['g1'])/n),100*(1-a['g1'].mean()/a['g0'].mean()),ci(100*(1-s(a['g1'])/s(a['g0']))),100*nn.mean()))
