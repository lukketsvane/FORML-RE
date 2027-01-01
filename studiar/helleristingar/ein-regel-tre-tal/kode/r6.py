"""Claim 4: the number of limbs, and the whole form (number and joining)."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
from eng import *
U=load();U['kind']=U.mclass
def cat(d,x,nx,reps=3,K=10,seed=0):
    """questions about a single thing x (0..nx-1), without and with the group; smoothing chosen inside the other folds"""
    rng=np.random.default_rng(seed);A=np.zeros(d.n);B=np.zeros(d.n);BB=np.array([.3,1,3,10,30,100,300,1000.])
    for r in range(reps):
        fo=folds(d.places,K,rng);N=np.zeros((K,d.G,nx));np.add.at(N,(fo[d.p],d.g,x),1);tot=N.sum(0)
        sm=lambda n,b:(n+b*((n.sum(0)+.5)/(n.sum()+.5*nx)))/(n.sum(1,keepdims=True)+b)
        q0=np.zeros((K,nx));q1=np.zeros((K,d.G,nx))
        for f in range(K):
            tr=tot-N[f];s=[sum((N[g]*np.log(sm(tr-N[g],b))).sum() for g in range(K) if g!=f) for b in BB];b=BB[int(np.argmax(s))];q0[f]=(tr.sum(0)+.5)/(tr.sum()+.5*nx);q1[f]=sm(tr,b)
        A-=np.log2(q0[fo[d.p],x])/reps;B-=np.log2(q1[fo[d.p],d.g,x])/reps
    return A,B
for name,E,(lo,hi) in (('clear, 4 to 12',U[U.clear],(4,12)),('clear, 2 to 16',U[U.clear],(2,16)),('as read, 4 to 12',U,(4,12)),('as read, 2 to 16',U,(2,16)),('clear, 6 to 12',U[U.clear],(6,12)),('strict, 4 to 12',U[U.strict],(4,12))):
    E=E[E.k.between(lo,hi)&E.kind.isin(KIND10)];sp=Space(lo,hi);L=Learn(sp);d=Data(E,sp,'kind');k=d.E.k.values-lo
    a,b=cat(d,k,hi-lo+1);print('##',name,'| mean number of limbs',{n[:9]:round(float(v),1) for n,v in E.groupby('kind').k.mean().items()});print(line('number of limbs',boot(d,a,b)))
    t=pd.crosstab(d.g,k).values.astype(float);h=lambda n:-(n[n>0]*np.log2(n[n>0]/n.sum())).sum();print('      plug-in saved %.1f of 100'%(100*(1-sum(h(t[g]) for g in range(d.G))/h(t.sum(0)))))
    if hi<=12 or name.startswith('clear'):
        o,_=run(d,L,1 if hi>12 else 2);u,v=o['tilt+counts'];u2,v2=o['all five mixed']
        print(line('joining, number known (all five)',boot(d,u2,v2)));print(line('whole form (all five)',boot(d,a+u2,b+v2)));print('      of the saving on the whole form, part due to the number: %.0f of 100'%(100*(a-b).sum()/((a-b).sum()+(u2-v2).sum())))
        # difference of shares, places resampled
        rng=np.random.default_rng(2);W=rng.multinomial(d.P,np.full(d.P,1/d.P),size=1000).astype(float);s=lambda z:W@sumby(d.p,d.P,z);q=(1-s(b)/s(a))-(1-s(v2)/s(u2));print('      share saved on the number minus share saved on the joining: %.1f [%.1f to %.1f]'%(100*((1-b.mean()/a.mean())-(1-v2.mean()/u2.mean())),*(100*np.percentile(q,[2.5,97.5]))))
    print('  t',round(time.time()-t0,1),flush=True)
