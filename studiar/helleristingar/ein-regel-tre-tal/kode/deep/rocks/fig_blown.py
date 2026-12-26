"""A ship, the same ship blown up (grey, by us), and a longer ship from the same rock."""
import sys;sys.path.insert(0,'deep/rocks')
from common import *
q=pd.read_parquet('deep/rocks/_g.parquet')
R=[('d06605e6','c67','c157'),('79307613','c32','c65'),('9d26de8c','c126','c145'),('7318ed56','_006','_002'),('1823f6e7','_007','_002'),('f7c52b2d','c61','c60'),('98e6bcb6','c42','c45'),('30c3442d','c104','c100')]
W,H=141,178;f=page(W,H);ax=canvas(f);B=51;y=H-6;xs=(1,34,89);HD=('a ship','the same, blown up','a longer ship on the same rock')
for x,t in zip(xs,HD): ax.text(x,H-.5,t,fontsize=9.5,style='italic',va='top')
T=[]
for z,a,b in R:
    g=q[q.draw==z];s=g[g.id.str.endswith(a)].iloc[0];l=g[g.id.str.endswith(b)].iloc[0];S,L=level(s),level(l);wl=np.vstack(L).max(0);ws=np.vstack(S).max(0);c=B/wl[0];T.append((S,L,c,wl[0]/ws[0],max(wl[1]*c,ws[1]*B/ws[0])));print(z,round(wl[0]/ws[0],2),s.c,l.c)
free=(y-1-sum(t[4] for t in T))/(len(T)-.5);print('free',free)
for S,L,c,k,h in T:
    y-=h
    put(ax,S,xs[0],y,c);put(ax,S,xs[1],y,c*k,'#a0a0a0');put(ax,L,xs[2],y,c);y-=free
f.savefig('deep/rocks/figs/blown.pdf');f.savefig('deep/rocks/figs/blown.png',dpi=150)
