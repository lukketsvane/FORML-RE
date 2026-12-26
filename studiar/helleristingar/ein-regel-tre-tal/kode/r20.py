"""What else could be told: the region, the book or archive the tracing comes from, all of it together."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng2 import *
sp=Space(6,12);L=Learn(sp);U=load();C=U[U.clear&U.k.between(6,12)].reset_index(drop=True);C['region']=C.country+'/'+C.region.astype(str);S=C[C.mclass.isin(KIND10)].reset_index(drop=True)
R={}
for c in (['mclass'],['country'],['region'],['source'],['mclass','source'],['mclass','region'],['mclass','country','technique','source']):
    d,o=run2(S,sp,L,c,1);R['+'.join(c)]=o['tilt+counts'];print('ten kinds |',line(' + '.join(c),boot(d,*o['tilt+counts'],B=1000)),round(time.time()-t0,1),flush=True)
b=R['mclass'][0];W=np.random.default_rng(1).multinomial(d.P,np.full(d.P,1/d.P),size=2000).astype(float);s=lambda z:W@sumby(d.p,d.P,z)
for n,x in (('kind less source',R['source'][1]-R['mclass'][1]),('kind, source known',R['source'][1]-R['mclass+source'][1]),('source, kind known',R['mclass'][1]-R['mclass+source'][1])): print('   %s %.1f [%.1f to %.1f] of 100'%(n,100*x.sum()/b.sum(),*(100*np.percentile(s(x)/s(b),[2.5,97.5]))))
print('t',round(time.time()-t0,1))
