"""All our 85 clear people with eight limbs whose names stand, sorted by form, in four bands as long as they are many, three abreast. The mark across each band stands where the count puts its end.
Nobody is picked and nobody left out; who stands where in a band is by lot. usage: eightyfive.py [out without ending] [lot]"""
import sys;sys.path[:0]=['work','v11'];OUT=sys.argv[1] if len(sys.argv)>1 else 'v12/marks/try/eightyfive';LOT=int(sys.argv[2]) if len(sys.argv)>2 else None;sys.argv=sys.argv[:1]
import eight
from eight import *
from scipy.ndimage import gaussian_filter1d
import cv2
ROWC,GREY='#858585','#7a7a7a';R=3
q=P[P.k==8].copy();q['f']=[IX[8][c] for c in q.cub_t33];ORD=[int(j) for j in np.argsort(-np.asarray(LAW[8]))];N={j:int((q.f==j).sum()) for j in ORD};E={j:len(q)*float(LAW[8][j]) for j in ORD};assert len(q)==85 and list(N.values())==[37,20,23,5];print('found',N,'by the count',{j:round(e,1) for j,e in E.items()})
def pic(fid):
    """the silhouette of a figure; an outline that was traced in steps of a pixel is drawn without the steps, as on the other plates"""
    O=outline(fid);L=[np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O];e=np.vstack(L);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=e.min(1)<1e-3*l
    if l[flat].sum()/l.sum()<.6: return full(fid,.003,.0002)
    px=np.percentile(l[flat],10);o=[]
    for p in O:
        v=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(v,axis=0).T))]
        if s[-1]<9*px: continue
        t=np.arange(0,s[-1],px/4);w=np.c_[[gaussian_filter1d(np.interp(t,s,v[:,i]),5.,mode='wrap') for i in (0,1)]].T;o.append(cv2.approxPolyDP(np.round(w*2**20).astype(np.int32)[:,None],.0012*2**20,True)[:,0]/2**20)
    return o
Z={f:pic(f) for f in q.id};BOX={f:np.ptp(np.vstack(z),0) for f,z in Z.items()}
def put(ax,fid,x,y,w,h,color):
    X=np.vstack(Z[fid]);lo,hi=X.min(0),X.max(0);s=min(w/(hi-lo)[0],h/(hi-lo)[1]);o=(lo+hi)/2;ax.add_patch(PathPatch(solid([(p-o)*s+[x,y] for p in Z[fid]]),facecolor=color,edgecolor='none',lw=0,zorder=3))
def stand(seed): return {j:q[q.f==j].sample(frac=1,random_state=seed).id.tolist() for j in ORD}
def crowding(S,w,h,pitch):
    """how close neighbours in a line come, and how close the line of the count: a gap under two millimetres weighs, a gap under one weighs much"""
    c=0.;wd=lambda f:BOX[f][0]*min(w/BOX[f][0],h/BOX[f][1]);p=lambda g,m:max(0,m-g)**4
    for j,I in S.items():
        e=int(round(E[j]))
        for i,f in enumerate(I):
            if i+R<len(I) and not i<e<=i+R: c+=p(pitch-(wd(f)+wd(I[i+R]))/2,2.4)
            if i<e<=i+R or i>=e>i-R: c+=3*p((pitch-wd(f))/2,1.9)
    return c
if __name__=='__main__':
    W0,H0=141.,120.;L=15.9;TOP=1.2;GAP=3.4;OVER=1.1;C=6.9;cw=(W0-L-.4)/(41/R);ch=(H0-TOP-3*GAP-OVER-.1)/(4*R);w,h=cw*.93,ch*.92;print('cell %.2f x %.2f'%(cw,ch))
    if LOT is None: LOT=min(range(3000),key=lambda s:crowding(stand(s),w,h,cw))
    S=stand(LOT);print('lot',LOT,'crowding',round(crowding(S,w,h,cw),2),'| place of the goat-like one',S[ORD[2]].index('naquane-naq1-t41'));fig=page(W0,H0);ax=canvas(fig);y=H0-TOP
    for b,j in enumerate(ORD):
        I=S[j];n,e=len(I),int(round(E[j]));mid=y-R*ch/2;xm=L+e/R*cw
        for i,f in enumerate(I): c,r=divmod(i,R);put(ax,f,L+(c+.5)*cw,y-(r+.5)*ch,w,h,ROWC if b==0 else INK)
        ax.plot([xm]*2,[y+OVER,y-R*ch-OVER],color=INK,lw=1.,zorder=6,solid_capstyle='butt')
        icon(ax,CODE[8][j],C,mid+4.6,12.6,1.6,color=ROWC if b==0 else INK);ax.text(C-1.,mid-5.2,str(n),fontsize=15,ha='right',va='center');ax.text(C+1.,mid-5.2,str(e),fontsize=15,ha='left',va='center',style='italic',color=GREY)
        if b==1: ax.text(xm+2.2,y+OVER-.2,'the count',fontsize=10.5,style='italic',ha='left',va='top')
        y-=R*ch+GAP
    fig.savefig(OUT+'.pdf');print(OUT,os.path.getsize(OUT+'.pdf')//1000,'kB')
