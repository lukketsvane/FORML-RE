"""usage: test.py 0|1. Three predictions about people with five or six limbs, read by the program alone (body2.py), in one half of the rocks. Writes nothing."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
from body2 import *
P=raw(int(sys.argv[1]),(5,6),4);G=P[(P.score>=7.5)&(P.tilt.abs()<45)].copy()
def hands(r):
    """the two arms; an arm that ends in a fork, with something held across it, has its hand at the fork"""
    a={'armL':r.aL,'armR':r.aR}
    if r.k==6 and r.e0part in a and r.e0at>.4:
        q=r.hip+r.trunk*(r.e0bx*r.n+r.e0by*r.v)-r.ways[r.e0part][0];s=-1 if r.e0part=='armL' else 1;g=float(np.degrees(np.arctan2(abs(q@r.n),-(q@r.v))));a[r.e0part]=g if (q@r.n)*s>=0 else (-g if q@r.v<0 else 360-g)
    return pd.Series(a)
G[['bL','bR']]=G.apply(hands,axis=1).to_numpy();G['near']=(G.bL-G.bR).abs()<20;G['na']=G.country=='NA'
G['between']=[r.k==6 and (r.e0at<.12 or r.e0part[:3]=='leg') and not(r.e0part[:3]=='leg' and r.e0at>.25) and r.e0part not in('armL','armR','head') and r.e0y<min(0,r.e0by)+.02 and abs(r.e0ang)<60 for r in G.itertuples()]
def chance(g): return sum((np.abs(q.bL.to_numpy()[:,None]-q.bR.to_numpy()[None])<20).mean()*len(q) for _,q in g.groupby('country'))/len(g)
e,n=G[~G.na],G[G.na];say=lambda t,x,ok:print(f'{t}: {x:.3f}',"held" if ok else "fell")
print(len(e),'people elsewhere on',e.rock.nunique(),'rocks,',len(n),'in Namibia on',n.rock.nunique());xe,xn=e.near.mean()-chance(e),n.near.mean()-chance(n)
print(f'arms within 20 degrees: elsewhere {e.near.mean():.3f}, by chance {chance(e):.3f}; Namibia {n.near.mean():.3f}, by chance {chance(n):.3f}')
say('1. elsewhere the arms agree more often than arms paired at random, and by at least .15 more than in Namibia',xe-xn,xe-xn>=.15)
m=((e.bL+e.bR)/2)[e.near].to_numpy();b=max(((m>=a)&(m<a+30)).mean() for a in range(0,180,5));say(f'2. of the {len(m)} people elsewhere whose arms agree, no band of 30 degrees holds more than .35',b,b<=.35)
s,t=e[e.k==6].between.mean(),n[n.k==6].between.mean();print(f'sixth limb between the legs: elsewhere {s:.3f} of {(e.k==6).sum()}, Namibia {t:.3f} of {(n.k==6).sum()}');say('3. the sixth limb hangs between the legs more often elsewhere than in Namibia, by at least .13',s-t,s-t>=.13)
