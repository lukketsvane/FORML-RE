"""Later hands at Aspeberget: older cuts grey, later cuts black."""
import sys;sys.path.insert(0,'work')
from recutdraw import *
if __name__=='__main__':
    I=[4,20,1,12,0,9];W,H=141,88;fig=page(W,H);ax=canvas(fig)
    for n,i in enumerate(I): recut(ax,i,W/4+(n%2)*W/2+(-2 if n%2==0 else 2),H-16-(n//2)*28,62 if i not in (9,20) else (40 if i==9 else 34))
    fig.savefig('work/figs/later.pdf');fig.savefig('work/figs/later.png',dpi=130)
