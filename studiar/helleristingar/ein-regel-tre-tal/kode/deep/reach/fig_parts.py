"""The openers of the parts: one figure, one rock, one mountain country. python deep/reach/fig_parts.py"""
from lib import *
from draw import compound,PathPatch
import matplotlib.pyplot as plt,json
HAND='depuch-mccarthy-1961-p17-m075';ROCK='ate:3b821caa';HEART=['syunik70-p367-04', 'geghama71-p092-12', 'syunik70-p137-01', 'geghama-martirosyan1981-w6-p191-01', 'geghama71-p073-05', 'syunik70-p283-04', 'geghama-martirosyan1981-w6-p174-03', 'syunik70-p322-07', 'geghama-martirosyan1981-w6-p211-07', 'syunik70-p376-08', 'geghama71-p135-01', 'syunik70-p096-08']
def save(fig,n): fig.savefig(f'deep/reach/figs/part-{n}.pdf');fig.savefig(f'deep/reach/figs/part-{n}.png',dpi=60);plt.close(fig)
if __name__=='__main__':
    also_atlas()
    q=np.ptp(np.vstack(outline(HAND)),0);H=158;fig=page(141,H);ax=canvas(fig);soft(ax,HAND,70.5,H/2,(H-1)/q[1]);save(fig,'hand')
    S=scenes();g=S[S.scene==ROCK];P=[placed(r.path,r.a,r.tx,r.ty) for r in g.itertuples()];G=[[np.array(p) for p in q] for q in json.load(open('deep/rocks/rest.json'))['tegneby']];A=np.vstack([p for q in P+G for p in q]);lo,hi=A.min(0),A.max(0);s=140/(hi-lo)[0];H=(hi-lo)[1]*s+1;fig=page(141,H);ax=canvas(fig)
    for q,ink in [(q,'#9a9a9a') for q in G]+[(q,INK) for q in P]: ax.add_patch(PathPatch(compound([np.c_[.5+(p[:,0]-lo[0])*s,H-.5-(p[:,1]-lo[1])*s] for p in q]),facecolor=ink,edgecolor='none',lw=0))
    print(g.site.iloc[0],g.source.iloc[0],len(g),'figures, height',round(H,1));save(fig,'eye')
    W,H=141,158;fig=page(W,H);ax=canvas(fig);n=3;m=len(HEART)//n
    for j,i in enumerate(HEART):
        q=np.ptp(np.vstack(outline(i)),0);s=min(40/q[0],35/q[1]);soft(ax,i,W/n*(j%n+.5),H-H/m*(j//n+.5),s)
    save(fig,'heart')
