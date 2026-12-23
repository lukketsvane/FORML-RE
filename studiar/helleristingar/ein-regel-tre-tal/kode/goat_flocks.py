"""Where is a goat from? Learn what a pair weighs from one book on Armenia and one on the Altai, and place flocks of goats from the other books by which weight makes their forms likelier. Clear figures only."""
import sys;sys.path.insert(0,'work')
from openw import *
E=sets()[0];G=E[(E['c1.0']==E.cub_t33)&(E.mclass=='caprid')];s=G.source.astype(str);B={'Syunik':G[s=='armenia-syunik'],'Geghama':G[s.str.contains('geghama')],'Kyzyl-Kel':G[s=='altai-kyzyl-kel'],'Kalbak-Tash':G[s=='kalbak-tash-kubarev']}
print({k:len(v) for k,v in B.items()});P=int(np.argmin(abs(W-.02)));L=LL[P:]   # a book of rows only must not forbid pairs
def learn(q): return int(np.argmax(L[:,q.j].sum(1)))
rng=np.random.default_rng(3);R={n:[] for n in (1,10,30)};W2=W[P:]
for a,a2 in (('Syunik','Geghama'),('Geghama','Syunik')):
    for b,b2 in (('Kyzyl-Kel','Kalbak-Tash'),('Kalbak-Tash','Kyzyl-Kel')):
        i,j=learn(B[a]),learn(B[b]);d={x:(L[i]-L[j])[B[x].j.to_numpy()] for x in (a2,b2)};o=[]
        for n in R:
            z=[];
            for x,sg in ((a2,1),(b2,-1)):
                t=sg*d[x][rng.integers(len(d[x]),size=(4000,n))].sum(1);z.append(((t>0)+.5*(t==0)).mean())
            R[n].append(np.mean(z));o.append(np.round(np.mean(z),2))
        print(f'{a} {W2[i]:.2f} against {b} {W2[j]:.2f}: placed {a2} and {b2}',o)
print({n:round(100*np.mean(v)) for n,v in R.items()})
