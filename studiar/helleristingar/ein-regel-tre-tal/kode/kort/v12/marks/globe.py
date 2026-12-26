"""Half a globe of figures. Down: the number of limbs, from the pole, where there is one form only. Across: what a fork weighs. Black: a kind that lives there, with the number of clear figures under it. Grey: a typical figure of the rule at that weight.
Every row has its shelf. A thread runs from a figure to the next of its kind below and stops short of every figure and every number. usage: globe.py [out without ending]"""
import sys,json,pickle,os;sys.path.insert(0,'work');OUT=sys.argv[1] if len(sys.argv)>1 else 'v12/marks/try/globe';sys.argv=sys.argv[:1]
import cv2
import matplotlib.patheffects as pe
from draw import *
from base import pd
import cut as CUT
from weight import CODE,PAIR,IX,grow
from fig_ruler import chair
R=json.load(open('work/weight.json'));KIND=[None,'ships','goats','four-legged','painted','other animals','mammals','chairs',None];WT=[1e-9]+[R[k]['w'] for k in KIND[1:8]]+[1e9];LAWS=[grow(w) for w in WT]
TYP={(j,k):int(np.floor((LAWS[j][k]*PAIR[k]).sum()+.5)) for j in range(9) for k in range(6,13)}
C0=pickle.load(open('work/globe_cut.pkl','rb'));K=range(6,13);PALE,THREAD='#959595','#c4c4c4'
PICK={(1,6):63760,(1,7):37604,(1,8):63783,(1,9):40662,(1,10):4804,(1,11):40533,(1,12):71886,(2,6):46959,(2,7):39717,(2,8):88648,(2,9):87532,(2,10):73705,(3,6):4979,(3,7):3576,(3,8):40756,(3,9):80524,(3,10):77406,(3,11):73353,(3,12):90486,(4,6):61705,(4,7):67476,(4,8):48186,(4,9):78802,(4,10):74182,(4,11):33004,(4,12):59396}
LIFE={(5,6):'793478b1-2436-49e1-8be3-b05f7fd0d993',(5,7):'36fd55bb-9078-4b60-9b8b-2cd8f7484cf3',(5,8):'ce6a78bc-3ef1-4d60-ab40-113eb84c7802',(6,6):'47fa6a39-4e55-46f9-a767-d2fb2befe8a9',(6,7):'dd52da0c-2d10-4f57-8013-6ffefbedcc40',(6,8):'9c6b6dd4-9057-4a6e-a05c-29489dec310d'}
def beast(key):
    im=cv2.imread(f'ext/phylopic/{key}.png',cv2.IMREAD_UNCHANGED);m=(im[...,-1] if im.ndim==3 else 255-im)>127;cs,_=cv2.findContours(np.pad(m.astype(np.uint8),4),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [np.c_[z[:,0,0],-z[:,0,1]].astype(float) for z in cs if len(z)>8]
def fitted(P,x,base,w,h,foot=True):
    """outlines as large as the box w by h allows, standing on base (or with their middle on it)"""
    X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(w/(hi-lo)[0],h/(hi-lo)[1]);o=np.array([(lo+hi)[0]/2,lo[1] if foot else (lo+hi)[1]/2]);Q=[(p-o)*s+[x,base] for p in P];Y=np.vstack(Q)[:,1];return Q,Y.min(),Y.max()
def ink(ax,Q,path,color): ax.add_patch(PathPatch(path(Q),facecolor=color,edgecolor='none',lw=0,zorder=3))
def rings(Q): V=[];C=[];[(V.append(np.r_[p,p[:1]]),C.extend([Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY])) for p in Q];return Path(np.vstack(V),C)
def halo(t,w=2.4): t.set_path_effects([pe.withStroke(linewidth=w,foreground='white')]);return t
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');OM=pd.read_parquet('work/o_organisms_open.parquet').set_index('key')
    W_,CX,S,END,POW=141.,73.3,15.9,.74,3.2                      # breadth, middle, step from kind to kind at the foot, breadth of the two ends as part of a step, how square the shoulders are
    H6=[10.6,13.0,14.4,15.2,15.7,16.,16.2];NUM,GAPT,GAPB,TOP,RUN=2.05,3.7,1.2,.6,15.;AX=20.4
    e=(S+END*S)/2;U=np.array([-3*S-e]+[j*S for j in range(-3,4)]+[3*S+e])
    B={12:AX+4.7};h=dict(zip(K,H6))
    for k in range(11,5,-1): B[k]=B[k+1]+h[k+1]+GAPB+2.6+GAPT
    pole=B[6]+h[6]+5.2;H=pole+.9+RUN+TOP;b=pole-AX;f=lambda y:np.maximum(0,1-(np.clip((y-AX)/b,0,1))**POW)**(1/POW);X=lambda j,y:CX+U[j]*f(y);print('height %.1f'%H,'share of the breadth, by row',{k:round(float(f(B[k]+h[k]/2)),2) for k in K})
    fig=page(W_,H);ax=canvas(fig);bad=[];few=[];TOPS={};BOT={}
    for k in K:
        for j in range(9):
            y=B[k];x=X(j,y+h[k]/2);w=.925*S*float(f(y+h[k]/2));n=R[KIND[j]]['limbs'][str(k)] if KIND[j] else 0;ok=None
            if n>=8 and (j,k) in PICK: q=D.loc[PICK[(j,k)]];kk,c,c1=int(q.k_t33),q.cub_t33,q['c1.0'];Q,lo,hi=fitted(outline(q.id),x,y,w,h[k]);ink(ax,Q,compound,INK)
            elif n>=8 and (j,k) in LIFE: q=OM.loc[LIFE[(j,k)]];kk,c,c1=int(q.k_t33),q.cub_t33,q['c1.0'];Q,lo,hi=fitted(beast(LIFE[(j,k)]),x,y,w,h[k]);ink(ax,Q,rings,INK)
            elif n>=8 and j==7: kk,c=k,CODE[k][int(np.argmax(PAIR[k]==TYP[(j,k)]))];c1=c;Q,lo,hi=fitted(chair('O112502'),x,y,w,h[k]*.84);ink(ax,Q,rings,INK)
            else:
                z=(END*.89 if j in (0,8) else .78)*S*float(f(y+h[k]/2));Q,lo,hi=fitted(C0[(j,k,TYP[(j,k)])],x,y,z,z);ink(ax,Q,CUT.path,PALE);TOPS[j,k],BOT[j,k]=hi,lo;assert n<8,(j,k,n);continue
            if kk!=k or c1!=c or PAIR[k][IX[k][c]]!=TYP[(j,k)]: bad.append((j,k,'limbs',kk,'clear',c1==c,'forks',int(PAIR[kk][IX[kk][c]]),'typical',TYP[(j,k)]))
            halo(ax.text(x,y-NUM,f'{n}',fontsize=7.5,ha='center',va='center',zorder=6));TOPS[j,k],BOT[j,k]=hi,y-GAPT+.5
    print('not typical or not clear:',bad)
    for j in range(9):                                                                  # the threads, each piece by itself
        for a,c in [(pole,TOPS[j,6]+GAPB)]+[(BOT[j,k]-.7,TOPS[j,k+1]+GAPB) for k in range(6,12)]+[(BOT[j,12]-.7,AX)]:
            yy=np.linspace(a,c,60)
            if j==4: ax.plot([CX]*2,[a,c],color=INK,lw=1.2,zorder=1,solid_capstyle='butt')
            else: ax.plot(X(j,yy),yy,color=THREAD,lw=.5,zorder=0,solid_capstyle='butt')
    Q,_,_=fitted(outline(D.id[67369]),CX,pole+.9,RUN,RUN);ink(ax,Q,compound,INK)
    for k in K: ax.text(X(0,B[k]+h[k]/2)-END*S*.475*float(f(B[k]+h[k]/2))-1.5,(TOPS[0,k]+BOT[0,k])/2,f'{k}',fontsize=10,ha='right',va='center')
    ax.text(CX-10.5,pole+.9+RUN*.45,'5',fontsize=10,ha='right',va='center');ax.text(CX-13.4,pole+.9+RUN*.45,'limbs',fontsize=10,ha='right',va='center',style='italic')
    NAME=['rows\nonly','Ships','Goats','Other\nfour-legged\nanimals','Painted\nfigures','Other real\nanimals','Real\nmammals','Chairs','forks\nonly'];PT=['0','1/9','1/3','1/2','1','1¾','3','8','∞'];num=lambda w:f'{w:.2f}'.lstrip('0')
    ax.plot([X(0,AX)-2.9,X(8,AX)+4.6],[AX]*2,color=INK,lw=.5)
    for j in range(9):
        x=X(j,AX);c=INK if 0<j<8 else '#7a7a7a';ax.text(x,AX-3.2,PT[j],fontsize=11.5 if j!=4 else 14,ha='center',va='center',fontweight='bold' if j==4 else 'normal',color=c)
        L=NAME[j].split('\n')+([num(WT[j])] if 0<j<8 else [])
        for i,t in enumerate(L): ax.text(x,AX-8.7-3.55*i-(.25 if t[-1].isdigit() else 0),t,fontsize=9,ha='center',va='baseline',color=c,style='italic' if t[-1].isdigit() else 'normal')
    ax.text(.3,AX-3.2,'a fork\nweighs',fontsize=9,ha='left',va='center',linespacing=.95,style='italic')
    fig.savefig(OUT+'.pdf');print(OUT,os.path.getsize(OUT+'.pdf')//1000,'kB',{KIND[j]:round(WT[j],3) for j in range(1,8)})
