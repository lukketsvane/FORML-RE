"""Two crowds and one line. Left, every clear person whose name held when it was checked by eye; right, every clear ship. A band for each number of limbs, the rows (grey) from the left,
every other form (pale) from the right. The line stands where they should meet by the count, and whatever stands on the wrong side of it is black. Which of the rows those are nobody can say, so they stand by lot.
The bands are as high on both pages, so the line is one and the same."""
import sys;sys.path[:0]=['work']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd
from draw import *
from fig_people import light,solid
from base import LAW
from weight import PAIR,grow
_L=pickle.load(open('v11/light.pkl','rb'));light=lambda f:_L[f]                # cached by cache.py
Q=pd.read_pickle('v11/Q.pkl');K=range(6,13);ROW={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};GREY,PALE='#838383','#b5b5b5';HOLLOW=False
P=Q[Q.mclass.isin(['anthropomorph','hunter_warrior'])];S=Q[Q.mclass=='bronze_age_ship']
def cell(ax,f,x,y,cw,ch,color,fill=.9):
    Z=light(f);X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=min(cw*fill/(hi-lo)[0],ch*fill/(hi-lo)[1]);o=(lo+hi)/2
    hol=HOLLOW and color==PALE;ax.add_patch(PathPatch(solid([(p-o)*s+[x,y] for p in Z]),facecolor='white' if hol else color,edgecolor='#808080' if hol else 'none',lw=.3 if hol else 0,zorder=3))
def crowd(ax,g,b,x0,W,y1,h,aspect,seed=0,fill=.9,share=1.,mark=True,gut=.5):
    """Lines of figures of one size. Left of the line stand as many as the count makes rows, right of it all the rest. The rows come from the left, the others from the right,
    and whatever has crossed the line is black and stands next to it. On each side of the line gut millimetres are left free. Returns how many have crossed."""
    n=len(g)+len(b);e=int(round(share*n));g=g.sample(frac=1,random_state=seed).id.tolist();b=b.sample(frac=1,random_state=seed).id.tolist();best=None;up=lambda m,r:-(-m//r)
    for r in range(1,n+1):
        s=min([h/r]+[w/up(m,r)/aspect for w,m in ((share*W-gut,e),((1-share)*W-gut,n-e)) if m])
        if best is None or s>best[0]+1e-9: best=(s,r)
    s,r=best;deal=lambda m:[m//r+(i<m%r) for i in range(r)];ch=h/r;cross=abs(len(g)-e)
    for w,m,x,own,oc,own_first in ((share*W-gut,e,x0,g[:e],GREY,True),((1-share)*W-gut,n-e,x0+share*W+gut,b[:n-e],PALE,False)):
        rest=(b[n-e:] if own_first else g[e:]);A=iter(own);B=iter(rest);N=deal(m);nb=len(rest);X=[0]*r;left=nb;i=0
        while left:                                                          # deal the crossed ones out over the lines, the longest lines first
            j=max(range(r),key=lambda j:(N[j]-X[j]>0,-X[j],N[j],-j));X[j]+=1;left-=1
        for i in range(r):
            for j in range(N[i]): black=j>=N[i]-X[i] if own_first else j<X[i];cell(ax,next(B) if black else next(A),x+(j+.5)*w/N[i],y1-(i+.5)*ch,min(w/N[i],s*aspect),ch,(INK if mark else PALE if own_first else GREY) if black else oc,fill)
    return cross
def bands(ax,q,X0,top,W,BAND,GAP,aspect,line=None,lw=1.,own=None,fill=.9):
    """a crowd in its bands, and the line; returns the y of each band"""
    y=top;Y={};line=line or ROW;Y['black']=0
    for k in BAND:
        z=q[q.k==k];g=z[z.pairs==2];b=z[z.pairs>2];n=len(z);h=BAND[k];Y[k]=y-h/2
        if n:
            Y['black']+=crowd(ax,g,b,X0,W,y,h,aspect,fill=fill,share=line[k])
        y-=h+GAP
    def stair(L):
        V=[];y=top;ks=list(BAND)
        for i,k in enumerate(ks): a=y+(GAP/2 if i else 0);b=y-BAND[k]-(GAP/2 if i<len(ks)-1 else 0);V+=[(X0+L[k]*W,a),(X0+L[k]*W,b)];y-=BAND[k]+GAP
        return np.array(V)
    if own is not None:                                                      # this line goes over the figures, so only the dots have a thin white edge
        V=stair(own);e=.45;u=lw+2*e;ax.plot(V[:,0],V[:,1],color='white',lw=u,zorder=5,dash_capstyle='butt',ls=(e/u,((1.2*lw+2*e)/u,(1.6*lw-2*e)/u)));ax.plot(V[:,0],V[:,1],color=INK,lw=lw,zorder=6,dash_capstyle='butt',ls=(0,(1.2,1.6)))
    V=stair(line);ax.plot(V[:,0],V[:,1],color=INK,lw=lw,zorder=8,solid_joinstyle='miter',solid_capstyle='butt')
    return Y
def weighed(w):
    """the share of rows at each number of limbs when a pair weighs w"""
    G=grow(float(w));return {k:float(np.asarray(G[k])[PAIR[k]==2].sum()/np.asarray(G[k]).sum()) for k in K}
def save(fig,name,dpi=130): fig.savefig(f'v11/figs/{name}.pdf');fig.savefig(f'v11/figs/{name}.png',dpi=dpi);print(name,os.path.getsize(f'v11/figs/{name}.pdf')//1000,'kB')
if __name__=='__main__':
    W=143.;LAB=7.;GAP=1.8;TOP=8.;BAND={6:58,7:34,8:27,9:21,10:17,11:15,12:14};H=TOP+sum(BAND.values())+GAP*(len(BAND)-1)+.6
    for q,aspect,name,title,left in ((P,.62,'coast_people','751 people',True),(S,2.3,'coast_ships','751 ships',False)):
        fig=page(W+LAB,H);ax=canvas(fig);X0=LAB if left else 0;Y=bands(ax,q,X0,H-TOP,W,BAND,GAP,aspect,lw=1.1)
        black=Y.pop('black');print(name,'black',black)
        for k,y in Y.items(): ax.text(X0-2 if left else X0+W+2,y,str(k),fontsize=11,ha='right' if left else 'left',va='center')
        ax.text(X0 if left else X0+W,H-1.,title,fontsize=15,ha='left' if left else 'right',va='top');save(fig,name);print(H)
