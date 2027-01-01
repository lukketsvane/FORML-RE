"""Where a hundred figures go as they gain limbs, one stream for every form. Grey, every limb on one line; black, all others. The breadth is how common a form is, by the count."""
import sys;sys.path.insert(0,'work')
from draw import *
from base import forms,LAW,feats
from alpha import step
P={k:np.asarray(LAW[k],float) for k in range(4,13)};T={}
for k in range(4,12): I,L=step(k);T[k]=P[k][:,None]*(I+L)/(2*k-3);assert np.allclose(T[k].sum(0),P[k+1])
ROW={k:next(j for j,f in enumerate(feats(k,True)) if f[2]<=1) for k in range(4,13)}
def crossings(o):
    c=0
    for k in range(4,12): E=np.array([(o[k].index(i),o[k+1].index(j),T[k][i,j]) for i in range(len(P[k])) for j in range(len(P[k+1])) if T[k][i,j]>0]);d=(E[:,None,0]-E[None,:,0])*(E[:,None,1]-E[None,:,1])<0;c+=(d*np.sqrt(E[:,None,2]*E[None,:,2])).sum()/2
    return c
o={k:[ROW[k]]+[j for j in np.argsort(-P[k]) if j!=ROW[k]] for k in P};best=(crossings(o),{k:list(v) for k,v in o.items()})
for it in range(60):
    for k in (range(5,13) if it%2==0 else range(11,4,-1)):
        X={}
        for m in P:
            x=0;X[m]={}
            for j in o[m]: X[m][j]=x+P[m][j]/2;x+=P[m][j]
        s={j:(T[k-1][:,j]@np.array([X[k-1][i] for i in range(len(P[k-1]))]))/T[k-1][:,j].sum() if it%2==0 else (T[k][j]@np.array([X[k+1][i] for i in range(len(P[k+1]))]))/T[k][j].sum() for j in range(len(P[k]))};o[k]=[ROW[k]]+sorted([j for j in s if j!=ROW[k]],key=s.get)
    c=crossings(o)
    if c<best[0]-1e-12: best=(c,{k:list(v) for k,v in o.items()})
o=best[1]
if __name__=='__main__':
    W,H=141,178;x0,w=9.5,131.5;top,h=H-5.5,H-12;lev=[0,.095,.19,.29,.395,.51,.635,.77,.92];Y={k:top-h*lev[k-4] for k in P};G={4:0,5:0,6:1.6,7:1.6,8:1.5,9:1.4,10:1.1,11:.95,12:.85};S={k:w-G[k]*(len(P[k])-1) for k in P};XX={};GREY='#a6a6a6'
    for k in P:
        x=x0;XX[k]={}
        for j in o[k]: XX[k][j]=(x,P[k][j]*S[k]);x+=P[k][j]*S[k]+G[k]
    fig=page(W,H);ax=canvas(fig)
    for k in range(4,12):
        A={};B={}
        for i in o[k]:
            x=XX[k][i][0]
            for j in o[k+1]:
                if T[k][i,j]>0: A[i,j]=(x,T[k][i,j]*S[k]);x+=T[k][i,j]*S[k]
        for j in o[k+1]:
            x=XX[k+1][j][0]
            for i in o[k]:
                if T[k][i,j]>0: B[i,j]=(x,T[k][i,j]*S[k+1]);x+=T[k][i,j]*S[k+1]
        ya,yb=Y[k],Y[k+1];m=(ya+yb)/2
        for (i,j),(a,wa) in sorted(A.items(),key=lambda t:-t[1][1]):
            b,wb=B[i,j];row=i==ROW[k] and j==ROW[k+1];V=[(a,ya),(a,m),(b,m),(b,yb),(b+wb,yb),(b+wb,m),(a+wa,m),(a+wa,ya),(a,ya)];C=[Path.MOVETO,Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.LINETO,Path.CURVE4,Path.CURVE4,Path.CURVE4,Path.CLOSEPOLY];ax.add_patch(PathPatch(Path(V,C),facecolor=GREY if row else INK,edgecolor='white',lw=.35,zorder=2 if row else 1))
    for j in o[12]: x,ww=XX[12][j];ax.add_patch(plt.Rectangle((x,Y[12]-5),max(ww,.05),5.05,facecolor=GREY if j==ROW[12] else INK,edgecolor='none',zorder=2))
    for k in P:
        ax.text(2.6,Y[k]-(1.2 if k==4 else 0),str(k),fontsize=11,ha='center',va='center')
        for j in o[k]:
            x,ww=XX[k][j]
            if ww>7.4: icon(ax,forms(k,True)[j],x+ww/2,Y[k]-(4.6 if k==4 else 0),7.4 if ww>9 else 6.1,1.15,kind=radial,color='white')
    fig.savefig('work/figs/delta.pdf');fig.savefig('work/figs/delta.png',dpi=150);print('crossings',round(best[0],2),{k:round(100*P[k][ROW[k]],1) for k in P})
