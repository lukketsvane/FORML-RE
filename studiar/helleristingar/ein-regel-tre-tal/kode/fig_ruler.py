"""The ruler. How much weight new limbs put on the body: 0, only the ends fork; 1/2, any stretch, the count; 1, only the body, rows. Clear figures only, with 95% intervals."""
import sys,json;sys.path.insert(0,'work')
import cv2
from base import *;from draw import *;from fig_people import solid
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
def shape(ax,C,x,y,s,color=INK):
    X=np.vstack(C);lo,hi=X.min(0),X.max(0);z=s/(hi-lo).max();P=[(c-(lo+hi)/2)*z+[x,y] for c in C];V=[];K=[]
    for p in P: V.append(np.r_[p,p[:1]]);K+=[Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(np.vstack(V),K),facecolor=color,edgecolor='none',zorder=3))
def chair(name):
    from chairs import silhouette,SRC
    b=silhouette(f'{SRC}/objekt_{name}_nn.png')[0].astype(np.uint8);c,_=cv2.findContours(np.pad(b,4),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [np.c_[q[:,0,0],-q[:,0,1]].astype(float) for q in c if len(q)>12]
def glyph(ch):
    import glob,io;from fontTools.ttLib import TTFont;f=TTFont(sorted(glob.glob('icons/noto-sans-egyptian*/**/*.woff*',recursive=True))[0]);f.flavor=None;f.save('work/_hiero.ttf');return TextPath((0,0),ch,size=100,prop=fm.FontProperties(fname='work/_hiero.ttf'))
if __name__=='__main__':
    R=json.load(open('work/ruler3.json'));D=pd.read_parquet('work/D.parquet').set_index('i')
    L=[('mammals','Real mammals',None),('other animals','Other real animals',None),('noise','Blots','blot'),('painted','Painted figures',74372),('person','People',25664),('signs','Hieroglyphs and icons','glyph'),('four-legged','Other four-legged animals',40736),('geometric','Geometric signs',29390),('goat','Goats, sheep and ibexes',39717),('sketches','Sketches of today','sketch'),('ship','Ships',63783)]
    assert all(R[a[0]]['clear']['alpha']<=R[b[0]]['clear']['alpha']+1e-9 for a,b in zip(L,L[1:])),[(l[0],R[l[0]]['clear']['alpha']) for l in L]
    W=141;rh=8.1;top=25;H=top+rh*len(L)+1;fig=page(W,H);ax=canvas(fig);x0,x1=69,137;X=lambda a:x0+(x1-x0)*a
    for a,t in ((0,'only the ends'),(.5,'any stretch:\nthe count'),(1,'only the body')): ax.plot([X(a)]*2,[1,H-top+3.2],color=INK if a==.5 else '#c9c9c9',lw=.8 if a==.5 else .5,zorder=1);ax.text(X(a) if a<1 else 141,H-14.2,t,fontsize=9.2,ha='center' if a<1 else 'right',va='top',linespacing=1.05)
    icon(ax,forms(8,True)[3],X(0),H-6.5,10.5,.8);icon(ax,forms(8,True)[1],X(.5),H-6.5,10.5,.8);icon(ax,forms(8,True)[0],X(1)-3,H-6.5,12,.8,kind=spine)
    for r,(k,t,i) in enumerate(L):
        y=H-top-(r+.5)*rh+1.5;c=R[k]['clear'];ax.text(9,y,t,fontsize=9.8,va='center');ax.text(63,y,f'{c["n"]:,}'.replace(',','\u2009'),fontsize=9.2,va='center',ha='right',color=INK)
        if isinstance(i,int): figure(ax,D.id[i],3.4,y,6.6)
        elif i=='blot':
            from others import blobs
            q,_=cv2.findContours(np.pad(blobs(1003,.45,12)[0],4),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);q=max(q,key=cv2.contourArea);shape(ax,[np.c_[q[:,0,0],-q[:,0,1]].astype(float)],3.4,y,6.6)
        elif i=='sketch':
            import pickle;K=pickle.load(open('work/stroke_pick.pkl','rb'));T=pd.read_pickle('work/stroke_table.pkl');w,d=K[[k for k in T.index if k in K][0]];Q=[np.c_[q[0],q[1]].astype(float)*[1,-1] for q in d];Z=np.vstack(Q);lo,hi=Z.min(0),Z.max(0);z=6.8/(hi-lo).max();[ax.plot(*(((q-(lo+hi)/2)*z+[3.4,y]).T),color=INK,lw=.8,solid_capstyle='round',zorder=3) for q in Q]
        elif i=='glyph': p=glyph('\U00013000');e=p.get_extents();z=6.6/max(e.width,e.height);ax.add_patch(PathPatch(p.transformed(Affine2D().translate(-(e.x0+e.x1)/2,-(e.y0+e.y1)/2).scale(z).translate(3.4,y)),facecolor=INK,edgecolor='none',zorder=3))
        ax.plot([X(c['ci'][0]),X(c['ci'][1])],[y]*2,color=INK,lw=.8,zorder=3);ax.plot(X(c['alpha']),y,'o',ms=5.4,color=INK,mec='white',mew=.5,zorder=5)
    fig.savefig('work/figs/ruler.pdf');fig.savefig('work/figs/ruler.png',dpi=150)
