"""Everything that is clear on the rocks, all 7,944 figures on one page, in the bands of page 28. It is as if four in ten were held to a row (half.py). At the left four tenths of every band, all of them rows and picked by lot, for nobody can say which were held. At the right the rest, and the line of the count among them. Twenty-seven are counted but not drawn: a hooked cross, a whole panel, and scraps of print. The figures are a millimetre or two, and a press would break the thinnest up into dots, so here no line is thinner than LEAST on paper and the two greys are darker than on the other pages."""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']
import coast,cv2,subprocess
from coast import *
from cache import faithful,OUT,MORE
OUT=OUT|MORE
HELD=.40;LEAST=.10;fine=coast.light;coast.GREY=GREY='#6a6a6a';coast.PALE=PALE='#a3a3a3'
def light(f,mm=2.2):
    """the outline with no more points than a figure of this size can show, unless a line would break"""
    o=[cv2.approxPolyDP((p*8192).astype(np.int32)[:,None],.022/mm*8192,True)[:,0]/8192. for p in fine(f)];o=[p for p in o if len(p)>2];return o if o and faithful(fine(f),o,.15) else fine(f)
coast.light=light
def cell(ax,f,x,y,cw,ch,color,fill=.9):
    Z=light(f);X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=min(cw*fill/(hi-lo)[0],ch*fill/(hi-lo)[1]);A=sum(.5*float(np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1))) for p in Z);pen=max(0,LEAST-2*abs(A)/sum(float(np.hypot(*np.diff(np.vstack([p,p[:1]]),axis=0).T).sum()) for p in Z)*s)
    ax.add_patch(PathPatch(solid([(p-(lo+hi)/2)*s+[x,y] for p in Z]),facecolor=color,edgecolor=color if pen else 'none',lw=pen/25.4*72,joinstyle='round',zorder=3))
coast.cell=cell
def grid(ax,g,x0,W,y1,h,aspect,color,fill):
    """lines of figures of one size, as many to a line as gives the largest"""
    n=len(g);best=max((min(h/r,W/-(-n//r)/aspect),r) for r in range(1,n+1));r=best[1];it=iter(g)
    for i in range(r):
        m=n//r+(i<n%r)
        for j in range(m): cell(ax,next(it),x0+(j+.5)*W/m,y1-(i+.5)*h/r,min(W/m,best[0]*aspect),h/r,color,fill)
if __name__=='__main__':
    W=150.;LAB=7.;AIR=4.;GAP=1.8;TOP=14.5;BAND={6:54.5,7:32,8:25,9:20,10:16,11:14,12:13};H=TOP+sum(BAND.values())+GAP*(len(BAND)-1)+.6;A=HELD*(W-LAB-AIR);B=W-LAB-AIR-A;X1=LAB+A+AIR
    fig=page(W,H);ax=canvas(fig);q=Q.copy();held=[];r=np.random.default_rng(3)
    for k in K: z=q[(q.k==k)];n=round(HELD*len(z));held+=list(r.choice(z[z.pairs==2].id.to_numpy(),n,replace=False))
    held=set(held);h=q[q.id.isin(held)];rest=q[~q.id.isin(held)];y=H-TOP
    for k in BAND: grid(ax,h[(h.k==k)&~h.id.isin(OUT)].sample(frac=1,random_state=1).id.tolist(),LAB,A,y,BAND[k],1.15,GREY,.94);ax.text(LAB-2,y-BAND[k]/2,str(k),fontsize=11,ha='right',va='center');y-=BAND[k]+GAP
    Y=bands(ax,rest[~rest.id.isin(OUT)],X1,H-TOP,B,BAND,GAP,1.15,lw=1.1,fill=.94);c=sum(abs((rest[rest.k==k].pairs==2).sum()-round(ROW[k]*(rest.k==k).sum())) for k in K);print('held',len(h),'the rest',len(rest),'black',Y.pop('black'),'with those not drawn',c,'not drawn',q.id.isin(OUT).sum(),{k:(int((rest[rest.k==k].pairs==2).sum()),round(ROW[k]*(rest.k==k).sum(),1)) for k in K})
    ax.text(LAB,H-1.,f'All {len(Q):,}',fontsize=15,ha='left',va='top')
    for x,t in ((LAB,'held, four in ten'),(X1,'by the count, six in ten')): ax.text(x,H-8.6,t,fontsize=11,ha='left',va='top',style='italic')
    fig.savefig('v11/figs/everything_full.pdf');fig.savefig('v11/figs/everything.png',dpi=130);subprocess.run([sys.executable,'g12/thin.py','v11/figs/everything_full.pdf','v11/figs/everything.pdf'],check=True);print(os.path.getsize('v11/figs/everything.pdf')//1000,'kB',round(H,1))
