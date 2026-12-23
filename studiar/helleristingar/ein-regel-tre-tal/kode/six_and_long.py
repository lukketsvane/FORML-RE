"""Claims 4 and 5, and whether goats of four regions share one w."""
import sys,json,time;sys.path.insert(0,'work')
from fit2 import *
t0=time.time();D=load();G=groups(D);r=np.random.default_rng(31);F1=json.load(open('work/fit1.json'));S6=SL[6];c6=npairs(6);R={}
print('CLAIM 4: clear figures with six limbs')
for n,q in G.items():
    X=counts(q,'clear')[1];a=X[:,S6];t3=a[:,c6==3].sum(1);t=a.sum(1);x,m=int(t3.sum()),int(t.sum());p,lo,hi=wilson(x,m);W=r.multinomial(len(X),np.ones(len(X))/len(X),size=4000);b=(W@t3)/np.maximum(W@t,1);bl,bh=np.percentile(b,[2.5,97.5]);w=lambda p:6*p/(1-p) if p<1 else np.inf
    s=counts(q,'strict')[1][:,S6].sum(0);xs,ms=int(s[c6==3].sum()),int(s.sum());ps=wilson(xs,ms);W1=F1[n+'|clear']['w'];pf=(W1/6)/(1+W1/6)
    R[n]=dict(x=x,n=m,p=p,wilson=[lo,hi],w=w(p),w_wilson=[w(lo),w(hi)],place=[float(bl),float(bh)],w_place=[float(w(bl)),float(w(bh))],strict=[xs,ms,*ps],w_strict=w(ps[0]),all=F1[n+'|clear']['w'],expected=pf*m)
    print(f"{n:22s} three pairs {x:4d} of {m:5d} = {100*p:5.1f}% Wilson {100*lo:.1f}-{100*hi:.1f} | w {w(p):6.3f} Wilson {w(lo):.3f}-{w(hi):.3f}; by place {w(bl):.3f}-{w(bh):.3f} | the w of 6 to 12 limbs ({W1:.3f}) expects {pf*m:.1f} | strict {xs} of {ms} = {100*ps[0]:.1f}% w {w(ps[0]):.3f}",flush=True)
print('count: 1 in 7 =',round(100/7,2),'%')
print('\nCLAIM 5: share of limbs in pairs in the long run')
def x_law(w): 
    S_=np.sqrt(1+14*w+w*w);rr=(w-1+S_)/4;return rr/(1+rr)
def x_eq(w): return np.sqrt(w)/(1+np.sqrt(w))
def exact(w,ks):
    """exact distribution of the number of pairs, limb by limb"""
    K=max(ks);p=np.zeros(K//2+2);p[2]=1.;o={}
    for k in range(5,K+1):
        c=np.arange(len(p));q=k-1;a=np.where(q-2*c>=0,w*(q-2*c),0);up=a/(a+q-3+2*c);p=p*(1-up)+np.concatenate([[0],(p*up)[:-1]])
        if k in ks: m=(p*c).sum();o[k]=(2*m/k,2*np.sqrt((p*c*c).sum()-m*m)/k)
    return o
g=np.exp(np.linspace(np.log(1e-6),np.log(1e6),4001));xx=x_law(g);print('x(w)+x(1/w)-1, largest',np.abs(xx+xx[::-1]-1).max(),'| x satisfies x=2p(x), largest miss',np.abs(2*g*(1-xx)/(g*(1-xx)+1+xx)-xx).max(),'| rises all the way',bool((np.diff(xx)>0).all()))
for n,w in (('ships',1/9),('goats',1/3),('sketches',.4),('all rock',.48),('other four-legged',.5),('count',1.),('other animals',1.75),('mammals',3.),('chairs',8.),('Yule-like none',2.)):
    e=exact(w,(6,8,12,16,50,200,1000,3000));print(f"w {w:.3f} {n:18s} x {x_law(w):.4f} x(1/w) {x_law(1/w):.4f} | equation {x_eq(w):.4f} | mean share at k: "+' '.join(f'{k}:{a:.3f}' for k,(a,_) in e.items())+f" | sd at 3000 {e[3000][1]:.4f}",flush=True)
print('fitted w:',{n:(round(R[n]['all'],3),round(float(x_law(R[n]['all'])),3)) for n in R})
# measured share of limbs in pairs among clear figures, against the law with the fitted w, same numbers of limbs
PC2=np.concatenate([2*npairs(k)/k for k in KK]);NP=np.concatenate([npairs(k) for k in KK])
print('\nshare of all limbs that sit in pairs, clear figures 6-12: measured / law / count');
for n,q in G.items():
    o=counts(q,'clear')[1].sum(0);L=lambda p:(expect(o,p)*2*NP).sum()/(o*KOF).sum();w=F1[n+'|clear']['w'];print(f"{n:22s} {(o*2*NP).sum()/(o*KOF).sum():.3f} / {L(flat(law(w))[0]):.3f} / {L(flat(COUNT)[0]):.3f}")
print('\nGOATS by region: one w for all four?')
names=['goats Syunik','goats Geghama','goats upper Indus','goats Altai']
for cut in ('clear','strict'):
    T=[counts(G[n],cut)[1] for n in names];O=np.stack([t.sum(0) for t in T]);wj,lj=fitw(O);w0,l0=fitw(O.sum(0));x=2*(lj.sum()-l0[0]);p=flat(law(w0))[0]
    Z=0;tot=0;B=2000
    for o in O:
        nn=nk(o).astype(int);z=np.concatenate([r.multinomial(nn[i],p[SL[k]]/p[SL[k]].sum(),size=B) for i,k in enumerate(KK)],1);Z=Z+fitw(z)[1];tot=tot+z
    z=2*(Z-fitw(tot)[1]);print(cut,'w',wj.round(3),'common',w0.round(3),'LR',round(float(x),1),'on 3, p',(1+(z>=x).sum())/(B+1),'luck 95%',round(float(np.percentile(z,95)),1))
    for i,n in enumerate(names):
        o=O[i];rest=O.sum(0)-o;wr=fitw(rest)[0][0];lr_=float(o@np.log(flat(law(wr))[0]));lc=float(o@LC);print(f"   {n:18s} own w {wj[i]:.3f}, w of the other regions {wr:.3f}: logL own {lj[i]:.1f}, from the others {lr_:.1f}, count {lc:.1f}")
json.dump(R,open('work/six.json','w'),indent=1,default=float);print(round(time.time()-t0,1),'s')
