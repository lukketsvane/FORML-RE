"""test.py 0|1. Three predictions on size and line, thresholds fixed on half 0. Kinds: people, goats, other four-legged animals, ships. Compared only within one drawing (Nordic) or one plate (books)."""
import sys,time;sys.path.insert(0,'deep/size')
from thick import *
H=int(sys.argv[1]);t0=time.time();also_atlas();d=table(H)
d=d[np.isfinite(d.mb)&(d.mb>0)&d.kind.isin(['person','goat','beast','ship'])&(d.k>=2)].copy();d['gk']=d.g+'|'+d.kind;d['ms']=d.mb/d.L;d['S']=d[['W','Hh']].min(axis=1)
def say(n,s,ok): print(f'{n}. {s}: '+('held' if ok else 'fell'),flush=True)
def slope(q,y):
    Z=np.log(q[['L',y]]);n=q.groupby('gk').L.transform('size');Z=(Z-Z.groupby(q.gk).transform('mean'))[n>1];return (Z[y]*Z.L).sum()/(Z.L**2).sum(),len(Z)
# 1 the line grows more slowly than the figure, the height keeps up
q=d[d.solid&(d.k>=3)&(d.kind!='ship')];r={k:(slope(x,'mb')[0],slope(x,'S')[0],slope(x,'mb')[1]) for k,x in q.groupby('kind')}
say(1,'breadth of the line grows as the size to a power between .35 and .65 in people, goats and other animals, and the shorter side of the figure to one at least .2 higher; '+', '.join(f'{k} {a:.2f} and {b:.2f} (n {n})' for k,(a,b,n) in r.items()),all(.35<a<.65 and b-a>=.2 for a,b,_ in r.values()))
# 2 which was larger
rng=np.random.default_rng(1);w=n=0.;N=0
for _,x in d.groupby('gk'):
    if len(x)<2: continue
    L,m=x.L.values,x.ms.values;i,j=np.triu_indices(len(x),1);s=np.where(L[i]>=L[j],1,-1);R=np.exp(np.abs(np.log(L[i]/L[j])));k=(R>=2)&(m[i]!=m[j]);z=((np.sign(m[j]-m[i])*s)>0)[k]
    if k.sum(): c=min(k.sum(),10);w+=c*z.mean();n+=c;N+=1
say(2,f'of two figures of one kind, one at least twice as long, the one with the finer line for its length is the larger, at least 75 times of 100: {100*w/n:.0f} ({N} groups)',w/n>=.75)
# 3 the large figure with the line of the small one
def match(fid,t):
    im=ras(fid);y,x=np.nonzero(im);L=max(np.ptp(x),np.ptp(y))+1;k,m=read(im);R=[(0.,m,k)]
    for _ in range(3):
        if abs(R[-1][1]/t-1)<.05: break
        r=max(0,R[-1][0]+(t-R[-1][1])*L/(2*(1-t))*(.75 if len(R)==1 else .8));k,m=read(fitbox(grow(im,r),SIZE));R.append((r,m,k))
    return min(R,key=lambda z:abs(np.log(z[1]/t)))[2]
q=d[d.solid&(d.k>=3)&(d.L>=60)&~d.id.isin(AVOID)];G=[x for _,x in q.groupby('gk') if len(x)>1];rng=np.random.default_rng(7);rng.shuffle(G);o=[]
for x in G:
    x=x.sort_values('L');L=x.L.values;I=[(a,b) for a in range(len(x)) for b in range(a+1,len(x)) if L[b]>=1.7*L[a]]
    if not I: continue
    a,b=I[rng.integers(len(I))];s,l=x.iloc[a],x.iloc[b]
    if s.ms>=l.ms: u,v=s.k,match(l.id,s.ms)
    else: u,v=match(s.id,l.ms),l.k
    o.append((s.k,l.k,max(u,1),max(v,1)))
    if len(o)>=700 or time.time()-t0>150: break
o=np.array(o,float);b,a=np.log(o[:,1]/o[:,0]).mean(),np.log(o[:,3]/o[:,2]).mean()
say(3,f'as carved the larger of two (1.7 times or more) has at least 20 of 100 more limbs, and with lines equally broad for the length the two differ by less than 9 of 100: {100*np.exp(b)-100:.0f} more as carved, {100*np.exp(a)-100:+.0f} with equal lines ({len(o)} pairs)',np.exp(b)>=1.2 and abs(a)<np.log(1.09))
print(round(time.time()-t0),'s')
