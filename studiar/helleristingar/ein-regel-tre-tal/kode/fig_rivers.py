"""The fourteen rivers that five springs can make. Grey: every tributary comes in along one line. Black: three pairs. With the mouth, each has six limbs."""
import sys;sys.path.insert(0,'work')
from draw import *
import cut
from weight import PAIR,IX
from form import canon
def trees(n):
    """all ways to join n springs, in order from left to right"""
    if n==1: return ['.']
    return [(a,b) for i in range(1,n) for a in trees(i) for b in trees(n-i)]
def river(t,r):
    """springs at the top, the mouth at the bottom; the figure as curves, and its form"""
    A={};P={};n=[0];x=[0.]
    def go(t):
        """springs side by side; two streams meet below the middle of the springs they drain, the lower the more there are"""
        u=n[0];n[0]+=1
        if t=='.': i=x[0];x[0]+=1;P[u]=np.array([.66*i+r.normal(0,.05),r.uniform(-.2,.12)]);A[u]=[];return u,i,i
        a,i,_=go(t[0]);b,_,j=go(t[1]);A[u]=[a,b];A[a].append(u);A[b].append(u);P[u]=np.array([.66*(i+j)/2+r.normal(0,.03),-.2-.47*(j-i)+r.normal(0,.03)]);return u,i,j
    u,*_=go(t);m=n[0];A[m]=[u];A[u].append(m);P[m]=P[u]+[r.normal(0,.08),-.75];S=[]
    for a in A:
        for b in A[a]:
            if a<b or b==m or a==m:
                if a>b: continue
                z=np.linspace(0,1,14)[:,None];d=P[b]-P[a];q=np.array([-d[1],d[0]]);S.append((a,b,P[a]+d*z+q*r.normal(0,.09)*z*(1-z)*2+q*.035*np.sin(z*6+r.uniform(0,6))*np.sin(np.pi*z)))
    return S,canon(A)
if __name__=='__main__':
    T=trees(5);W,H=141,55;fig=page(W,H);ax=canvas(fig);n=[0,0]
    for i,t in enumerate(T):
        r=np.random.default_rng([5,i]);S,c=river(t,r);p=int(PAIR[6][IX[6][c]]);n[p-2]+=1;S=[(a,b,C*[1,-1]) for a,b,C in S];X=np.vstack([s[2] for s in S]);m=(X.min(0)+X.max(0))/2;w=3.1;P,*_=cut.trace(S,.19,r,rough=1.25,frame=(m,w));x,y=10.07+20.14*(i%7),H-13.2-28.5*(i//7);ax.add_patch(PathPatch(cut.path([q*w*6.3+[x,y] for q in P]),facecolor=INK if p==3 else '#9d9d9d',edgecolor='none'))
    print('on one line',n[0],'three pairs',n[1]);fig.savefig('work/figs/rivers.pdf');fig.savefig('work/figs/rivers.png',dpi=170)
