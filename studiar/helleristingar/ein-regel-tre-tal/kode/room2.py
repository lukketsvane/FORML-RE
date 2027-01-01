"""If makers had liked likeness of the two sides (or hated it), how much of 'the way from the count' would then have lain in the order? Same joints as found, order bent by a factor f per mirror."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from joints import *
import pickle
R=pickle.load(open('work/room.pkl','rb'));B=json.load(open('work/joints.json'))
from law import aut
from mlib import canon as cn_
# number of mirrors per open form, from the size of the group that fits it onto itself (log2; joints of three alike count log2 6)
N=LL.shape[1];mir=np.zeros(N)
for i,(k,m) in REV.items(): mir[i]=np.log2(aut(m))
def bend(f):
    """KL in bits of the bent order law against the count's order law, for every joint set"""
    kl=np.zeros(N)
    for g,ix,c,p,_ in CLS:
        pj=np.bincount(c,weights=p);q=p/pj[c]
        for s in range(len(pj)):
            m=np.flatnonzero(c==s)
            if len(m)<2: continue
            a=q[m];d=mir[ix[m]];r=a*f**(d-d.min());r/=r.sum();kl[ix[m]]=(r*np.log2(r/a)).sum()
    return kl
mx=np.zeros(N)
for g,ix,c,p,_ in CLS:
    pj=np.bincount(c,weights=p);q=p/pj[c]
    for s in range(len(pj)):
        m=np.flatnonzero(c==s)
        if len(m)>1: mx[ix[m]]=-np.log2(q[m].min())
FF=(.5,.7,1.25,1.5,2.,4.);KL={f:bend(f) for f in FF};KS={f:bend(f**.31) for f in FF}
for n in ('ships','goats','four','painted','people','allrock','mammals','thrown'):
    j=R['j'][n];a=B[n]['joints']['bits'];b=B[n]['strung']['bits'];sd=B[n]['strung']['sd']/2/len(j)/np.log(2)
    print(f"{n:9s} joints {1000*a:6.1f}, order found {1000*b:5.1f} (one sd of luck {1000*sd:4.1f}) | if a mirror were f times as liked, thousandths: "+'  '.join(f"f={f}: {1000*KL[f][j].mean():5.1f} (after blur {1000*KS[f][j].mean():4.1f}; share of joints {100*a/(a+KL[f][j].mean()):3.0f}, after blur {100*a/(a+KS[f][j].mean()):4.1f})" for f in FF)+f" | rarest order always: {1000*mx[j].mean():.0f}")
