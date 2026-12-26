"""The runner without the sixth limb, and the seven that come of setting it on each of the seven stretches: six rows (grey), once three pairs (black). In place 5 it is where the painter had it."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from seven import *
OUT=cv2.distanceTransform((less==0).astype(np.uint8),cv2.DIST_L2,5)/s
far=lambda p:OUT[int(np.clip(round((.5-p[1])*s+pad),0,N-1)),int(np.clip(round((p[0]+.5)*s+pad),0,N-1))]
def best(j,fs=(.3,.4,.5,.6,.7),grow=1.1):
    b=None
    for f in fs:
        for side in (1,-1):
            for tilt in (-.5,-.3,-.1,.1,.3,.5):
                P,line,z=place(j,f,side,tilt,grow);t=line[-1]
                if abs(t[0])>.60 or abs(t[1])>.56: continue
                q=far(t)+.6*far(line[len(line)*2//3])-.03*abs(tilt)-.05*abs(f-.5)
                if b is None or q>b[0]: b=(q,f,side,tilt,grow)
    return b[1:]
PICK={0:(.5,1,.05,1.)}
if __name__=='__main__':
    W0,H0=141.,186.;fig=page(W0,H0);ax=canvas(fig);z=41.5;G='#9a9a9a'
    def put(m,c,x,y,lines):
        ax.add_patch(PathPatch(compound([q*z+np.array([x,y]) for q in vec(m)]),facecolor=c,edgecolor='none',zorder=2))
        for p in lines: q=p*z+np.array([x,y]);ax.plot(q[:,0],q[:,1],color='white',lw=.9,solid_capstyle='round',zorder=4)
    at=lambda n:(23+(n%2)*76,H0-25.5-(n//2)*46.4)
    ax.add_patch(PathPatch(compound([q*z+np.array(at(0)) for q in vec(less)]),facecolor='white',edgecolor=INK,lw=.8,zorder=2))
    for p in A7: q=p*z+np.array(at(0));ax.plot(q[:,0],q[:,1],color=INK,lw=.9,solid_capstyle='round',zorder=4)
    for j in range(7):
        x,y=at(j+1)
        if j==4: m,line=full,goner
        else: m,line=make(j,*PICK.get(j,best(j)))
        put(m,INK if j==1 else G,x,y,A7+[line]);ax.text(x+23,y+19,str(j+1),fontsize=17,ha='left',va='center',color=INK)
    fig.savefig('v11/figs/seven.pdf');fig.savefig('v11/figs/seven.png',dpi=90)
