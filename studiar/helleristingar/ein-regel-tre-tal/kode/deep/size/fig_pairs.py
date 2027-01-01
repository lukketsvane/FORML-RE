"""Pairs: a small and a large figure of one kind from one rock or plate, at their true relative size."""
import sys;sys.path.insert(0,'deep/size')
from sizes import *
also_atlas();A=pd.read_parquet('deep/size/match_far1.parquet');A=A[~A.s.isin(AVOID)&~A.l.isin(AVOID)].reset_index(drop=True);B=pd.read_parquet('deep/size/cand1.parquet')
P=eval(open("deep/size/pairs.txt").read())
W,H=141,178;it=[]
for t,i in P:
    x=(A if t=='a' else B).loc[i];q=[np.ptp(np.vstack(outline(z)),0) for z in (x.l,x.s)];it.append((x.l,x.s,q[0],q[1]/x.R,t+str(i),x.R))
def rows(S,g=2.2,G=6.):
    """shelves: every pair S mm for the longest side of the large one (upright figures less), left to right"""
    R=[];r=[];w=0
    for z in it:
        s=S*(.92 if z[2][1]>z[2][0]*1.3 else 1);ww=z[2][0]*s+z[3][0]*s+g
        if len(r)==3: R.append(r);r=[];w=0
        r.append((z,s,ww));w+=ww+G
    R.append(r);return R
def height(R): return sum(max(z[2][1]*s for z,s,_ in r) for r in R)
fig=page(W,H);ax=canvas(fig);S=23.6;R=rows(S);h=height(R);gap=(H-h-1)/(len(R)-1);print(len(it),len(R),h,gap);y=H-.5
for r in R:
    hh=max(z[2][1]*s for z,s,_ in r);y-=hh;col=[W/6-1,W/2,W*5/6+1]
    for c,(z,s,w) in zip(col,r):
        x=c-(w-2.2)/2-1.1;a,b=z[3]*s,z[2]*s;soft(ax,z[1],x+a[0]/2,y+a[1]/2,s/z[5]);soft(ax,z[0],x+a[0]+2.2+b[0]/2,y+b[1]/2,s)
        if '--id' in sys.argv: ax.text(x,y+hh,z[4],fontsize=6,color='red')
    y-=gap
fig.savefig('deep/size/figs/pairs.pdf');fig.savefig('deep/size/figs/pairs.png',dpi=150)
