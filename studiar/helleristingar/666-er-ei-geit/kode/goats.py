"""goats counted on the outline: how often do the lines that end free bend, by our limit of 60 degrees? Every figure filed as a goat from
the upper Indus (Pakistan), and 1,500 from everywhere else, drawn by lot.   python goats.py PART PARTS"""
import sys;p,n=int(sys.argv[1]),int(sys.argv[2]);S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode'];sys.argv=['x']
from hornbend import *
import pandas as pd
d=pd.read_parquet(S+'work/D.parquet',columns=['country','mclass','source']);G_=(d.mclass=='caprid').values;PK=(d.country=='PK').values;R={}
I=np.flatnonzero(G_&PK).tolist()+sorted(np.random.default_rng(31).choice(np.flatnonzero(G_&~PK&~d.source.str.startswith('archive:').values),1500,replace=False).tolist())
for i in I[p::n]:
    g,P,D,k,oo,L,G=limbs(i,900);R[i]=sorted((len(bends(P[w],np.median([D[int(y),int(x)] for x,y in P[w]]))[1]) for l,w in L[:3]),reverse=True)      # the three longest
pickle.dump(R,open(S+f'tal/goats_{p}.pkl','wb'));print(p,len(R))
