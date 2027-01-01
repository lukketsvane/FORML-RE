"""Ten pairs, both drawn to one length. Which was the larger on the rock?"""
import sys;sys.path.insert(0,'deep/size')
from sizes import *
also_atlas();A=pd.read_parquet('deep/size/match_far1.parquet');A=A[~A.s.isin(AVOID)&~A.l.isin(AVOID)].reset_index(drop=True)
I=[174,63,66,95,101,144,5,2,245,183];LEFT=[0,1,1,0,1,0,0,1,0,1]   # 1: the larger stands on the left
W=141;S=29.;ax=None;R=[]
def ext(i): return np.ptp(np.vstack(outline(i)),0)
h=[]
for r in range(5): h.append(max(ext(z)[1]*min(S,24/ext(z)[1]) for i in I[2*r:2*r+2] for z in (A.s[i],A.l[i])))
G=8.;H=sum(h)+G*4+1;fig=page(W,H);ax=canvas(fig);y=H-.5;ans=[]
for r in range(5):
    y-=h[r]
    for c in (0,1):
        n=2*r+c;x=A.loc[I[n]];p=(x.l,x.s) if LEFT[n] else (x.s,x.l);s=min(S,*[24/ext(z)[1] for z in p]);X0=6+c*73.5
        for j,z in enumerate(p): e=ext(z);soft(ax,z,X0+14.6+j*31.6,y+e[1]*s/2,s)
        ax.text(X0-5.5,y+.2,str(n+1),fontsize=10,va='bottom',style='italic');ans.append((n+1,'left' if LEFT[n] else 'right',round(x.R,1),'rule right' if x.ms>x.ml else 'rule wrong',x.kind))
    y-=G
fig.savefig('deep/size/figs/which.pdf');fig.savefig('deep/size/figs/which.png',dpi=150);print(H,ans)
