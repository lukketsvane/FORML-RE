"""How many questions, answered yes or no, are needed to find the forms of a hundred clear figures when the number of limbs is known. One cut for each question, tied in fives. Grey, the questions that are no longer needed."""
import sys;sys.path.insert(0,'work')
from draw import *
import cut
STEP=[('All forms equally likely',154,None),('We know the count',102,'52 saved'),('We have seen figures at other places',88,'14 more saved'),('We are told what each figure shows',83,'5 more saved')]
W=141;PER=80;LH=8.6;TH=5.6;H=sum(TH+LH*2+2.6 for _ in STEP)-1.5;fig=page(W,H);ax=canvas(fig);r=np.random.default_rng(154);U=W/(PER/5)
def stroke(x,y,w,h,col,s):
    z=np.linspace(0,1,9)[:,None];R=np.random.default_rng(cut.seed('ladder',s));C=np.array([[0,-h/2]])+z*[[w,h]]+np.c_[R.normal(0,.12)*np.sin(np.pi*z[:,0]),0*z[:,0]];P=cut.trace([(0,1,C)],.86,R,N=170,rough=.7,frame=(np.zeros(2)+[w/2,0],9.5))[0];ax.add_patch(PathPatch(cut.path([p*9.5+[x+w/2,y] for p in P]),facecolor=col,edgecolor='none',zorder=4 if col==INK else 3))
y=H;was=154
for j,(t,n,s) in enumerate(STEP):
    ax.text(0,y-.4,t,fontsize=9.8,va='top');ax.text(W,y-.4,str(n),fontsize=11,va='top',ha='right',fontweight='bold')
    if s: ax.text(W-9,y-.55,s,fontsize=9.4,va='top',ha='right',style='italic')
    y-=TH
    for i in range(was):
        l,m=divmod(i,PER);b,q=divmod(m,5);x=b*U+1.15;yy=y-LH*(l+.5);col=INK if i<n else '#c6c6c6'
        if q<4: stroke(x+q*1.45,yy+r.normal(0,.1),r.normal(0,.12),6.3*r.uniform(.94,1.06),col,(j,i))
        else: stroke(x-.7,yy,5.5,-4.3*r.uniform(.9,1.1),col,(j,i))
    y-=LH*2+2.6;was=n
fig.savefig('work/figs/ladder.pdf');fig.savefig('work/figs/ladder.png',dpi=150);print('height',round(H,1))
