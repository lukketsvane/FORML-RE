"""What are the pairs of the clear real animals? Two legs side by side, two ears or horns, tail and leg ... by the place of the two tips in the outline."""
import sys;sys.path.insert(0,'work')
from lib import *
import cv2;cv2.setNumThreads(1)
from others import organism
from skel2 import Tree,body
from final import TAU,S
out=[]
for which in ('mammal','other'):
    q=pd.read_csv(f'work/{which}.csv')
    for x in q.itertuples():
        f=body(organism(f'ext/phylopic/{x.key}.png'),2)[0];t=Tree(f);t.prune(TAU*S,1.);ys=np.nonzero(f.any(1))[0];xs=np.nonzero(f.any(0))[0];y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
        for u in [u for u in t.inc if t.inc[u] and t.deg(u)==3]:
            T=[]
            for i in t.inc[u]:
                a,b,L,P=t.E[i];v=b if a==u else a
                if t.deg(v)==1: T.append(((t.N[v,0]-x0)/(x1-x0),(t.N[v,1]-y0)/(y1-y0),L/S))
            if len(T)==2:
                low=[p[1]>.72 for p in T];end=[min(p[0],1-p[0])<.3 for p in T];kind='two legs' if all(low) else ('two at the top' if all(p[1]<.45 for p in T) else ('one leg and another' if any(low) else 'other'));out.append((which,x.key,x.name,x.k_t33,x.p,kind,abs(np.log(T[0][2]/T[1][2]))))
O=pd.DataFrame(out,columns=['set','key','name','k','p','kind','uneven']);O.to_csv('work/pairs_animals.csv',index=False);print(pd.crosstab(O.set,O.kind,margins=True).to_string());print(O[O.k==6].groupby(['set','p']).kind.value_counts().unstack().fillna(0).astype(int).to_string())
