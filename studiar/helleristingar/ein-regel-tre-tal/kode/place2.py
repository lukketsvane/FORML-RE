"""Placing flocks, each of the four books on its own: is seven in ten the chance for any flock, or the mean of nearly always and hardly ever?"""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from openw import *
E=sets()[0];G=E[(E['c1.0']==E.cub_t33)&(E.mclass=='caprid')];s=G.source.astype(str);B={'Syunik':G[s=='armenia-syunik'],'Geghama':G[s.str.contains('geghama')],'Kyzyl-Kel':G[s=='altai-kyzyl-kel'],'Kalbak-Tash':G[s=='kalbak-tash-kubarev']}
P=int(np.argmin(abs(W-.02)));L=LL[P:];learn=lambda q:int(np.argmax(L[:,q.j].sum(1)));rng=np.random.default_rng(3);W2=W[P:];T={k:{n:[] for n in (1,10,30,100)} for k in B}
for a,a2 in (('Syunik','Geghama'),('Geghama','Syunik')):
    for b,b2 in (('Kyzyl-Kel','Kalbak-Tash'),('Kalbak-Tash','Kyzyl-Kel')):
        i,j=learn(B[a]),learn(B[b])
        for x,sg in ((a2,1),(b2,-1)):
            d=(L[i]-L[j])[B[x].j.to_numpy()];o=[]
            for n in (1,10,30,100):
                t=sg*d[rng.integers(len(d),size=(4000,n))].sum(1);v=((t>0)+.5*(t==0)).mean();T[x][n].append(v);o.append(round(100*v))
            print(f'learnt from {a} {W2[i]:.2f} and {b} {W2[j]:.2f}: flocks of 1, 10, 30, 100 goats from {x} placed rightly {o} of 100')
print({k:{n:round(100*np.mean(v)) for n,v in d.items()} for k,d in T.items()});print({n:round(100*np.mean([np.mean(T[k][n]) for k in T])) for n in (1,10,30,100)})
