"""The carving beside each chapter: chapter n has a figure with n+1 limb tips. Chosen by eye among the solid figures (heads.json)."""
import sys;sys.path.insert(0,'work')
from draw import *
import json
W,H=30.,20.   # mm, the box a head must fit in; the text scales it by .82
if __name__=='__main__':
    I=json.load(open('work/heads.json'));sh=page(10*32,2*26);bx=canvas(sh)
    for n,f in enumerate(I,1):
        P=outline(f);X=np.vstack(P);lo,hi=X.min(0),X.max(0);w,h=hi-lo;s=min(W/w,H/h);fig=page(w*s+.4,h*s+.4);ax=canvas(fig);soft(ax,f,.2-lo[0]*s,.2-lo[1]*s,s,INK);fig.savefig(f'work/figs/head-{n:02d}.pdf');plt.close(fig)
        x,y=1+32*((n-1)%10),(4 if n>10 else 30);soft(bx,f,x-lo[0]*s,y-lo[1]*s,s,INK);bx.text(x,y-2.5,f'{n}: {n+1} limbs',fontsize=6)
    sh.savefig('work/figs/heads.png',dpi=130)
