"""Half a globe of figures. Down: the number of limbs, from the pole, where there is one form only. Across: what a new pair weighs. Grey: a typical figure of the rule at that weight. Black: a kind that lives there, with the number of clear figures under it. Below: the true places."""
import sys,json,pickle,os;sys.path.insert(0,'work')
import cv2
from draw import *
from base import pd
import cut as CUT
from weight import CODE,PAIR,IX,grow,long
from fig_ruler import shape,chair
R=json.load(open('work/weight.json'));KIND=[None,'ships','goats','four-legged','painted','other animals','mammals','chairs',None];WT=[1e-9]+[R[k]['w'] for k in KIND[1:8]]+[1e9];LAWS=[grow(w) for w in WT]
TYP={(j,k):int(np.floor((LAWS[j][k]*PAIR[k]).sum()+.5)) for j in range(9) for k in range(6,13)}
GREY='#8f8f8f';CACHE='work/globe_cut.pkl';C0=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else {}
def comb(k,sd):
    """a row, drawn as a comb"""
    r=np.random.default_rng([sd,k]);h=r.uniform(-.13,.13);n=k-2;x=np.linspace(-.5,.5,80);B=np.c_[x,h*(4*x*x-1)];at=np.linspace(.1,.9,n)+r.normal(0,.01,n);side=r.choice([-1,1]);lean=r.normal(0,.3);ln=r.uniform(.27,.38);S=[(0,1,B)]
    for q,a in enumerate(at):
        i=int(a*79);g=B[min(i+1,79)]-B[max(i-1,0)];th=np.arctan2(g[1],g[0])+side*(np.pi/2+lean+(a-.5)*.25);t=np.linspace(0,1,14)[:,None];d=np.array([np.cos(th),np.sin(th)]);p=np.array([-d[1],d[0]]);S.append((2+q,40+q,B[i]+d*ln*r.uniform(.88,1.12)*t+p*.05*side*t**2))
    return S,.036 if k<11 else .031,r
def drawn(ax,j,k,x,y,s,hollow=False):
    cs=TYP[(j,k)];key=(j,k,cs)
    if key not in C0:
        if cs==2 and j==0: S,br,r=comb(k,100*j+3)
        else:
            q=np.where(PAIR[k]==cs,LAWS[j][k],0);i=int(np.random.default_rng([5,j,k]).choice(len(q),p=q/q.sum()));r=np.random.default_rng([9,j,k])
            for w in ((.036,.042),(.031,.036),(.027,.031),(.02,.025)):
                L=CUT.lay(CODE[k][i],r,bend=.5,spread=1.2 if k<11 else 1.05,w=w,tries=500,lim=(.55,1.35),shape=1.15)
                if L: break
            S,br=L
        C0[key]=CUT.trace(S,br,r)[0]
    ax.add_patch(PathPatch(CUT.path([p*s+[x,y] for p in C0[key]]),facecolor='white' if hollow else GREY,edgecolor=INK if hollow else 'none',lw=.55 if hollow else 0,zorder=3))
def beast(ax,key,x,y,s,color=INK):
    im=cv2.imread(f'ext/phylopic/{key}.png',cv2.IMREAD_UNCHANGED);m=(im[...,-1] if im.ndim==3 else 255-im)>127;cs,_=cv2.findContours(np.pad(m.astype(np.uint8),4),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);shape(ax,[np.c_[z[:,0,0],-z[:,0,1]].astype(float) for z in cs if len(z)>8],x,y,s,color)
PICK={(1,6):63760,(1,7):37604,(1,8):63783,(1,9):40662,(1,10):4804,(1,11):40533,(1,12):71886,(2,6):46959,(2,7):39717,(2,8):88648,(2,9):87532,(2,10):73705,(3,6):4979,(3,7):3576,(3,8):40756,(3,9):80524,(3,10):77406,(3,11):73353,(3,12):90486,(4,6):61705,(4,7):67476,(4,8):48186,(4,9):78802,(4,10):74182,(4,11):33004,(4,12):59396}
LIFE={(5,6):'793478b1-2436-49e1-8be3-b05f7fd0d993',(5,7):'36fd55bb-9078-4b60-9b8b-2cd8f7484cf3',(5,8):'ce6a78bc-3ef1-4d60-ab40-113eb84c7802',(6,6):'47fa6a39-4e55-46f9-a767-d2fb2befe8a9',(6,7):'dd52da0c-2d10-4f57-8013-6ffefbedcc40',(6,8):'9c6b6dd4-9057-4a6e-a05c-29489dec310d'}
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');OM=pd.read_parquet('work/o_organisms_open.parquet').set_index('key')
    W_,H=141,188;fig=page(W_,H);ax=canvas(fig)
    Y={5:174.5,6:155.6,7:138.2,8:120.4,9:102.2,10:83.4,11:64,12:43.6};SZ={5:12.8,6:7.8,7:9.6,8:10.8,9:11.6,10:12.4,11:13.2,12:14};y0,a,b=30,58.6,152.;cx=74.5
    X=lambda j,y:cx+(j-4)/4*a*np.sqrt(max(0,1-((y-y0)/b)**2));yy=np.linspace(31.6,y0+b,300)
    for j in range(9):
        if j!=4: ax.plot([X(j,y) for y in yy],yy,color='#cbcbcb',lw=.45,zorder=0)
    for k in range(5,12): ax.plot([cx,cx],[Y[k]-SZ[k]/2-(3.7 if k>5 else 1.3),Y[k+1]+SZ[k+1]/2+1.],color=INK,lw=1.2,zorder=1,solid_capstyle='butt')
    ax.plot([cx,cx],[Y[12]-SZ[12]/2-3.7,31.6],color=INK,lw=1.2,zorder=1);bad=[];few=[]
    for k in range(6,13):
        for j in range(9):
            x,y,s=X(j,Y[k]),Y[k],SZ[k];ax.add_patch(plt.Circle((x,y),s*.58,color='white',zorder=1.5,lw=0));n=R[KIND[j]]['limbs'][str(k)] if KIND[j] else 0
            if n>=8 and (j,k) in PICK and PICK[(j,k)]:
                q=D.loc[PICK[(j,k)]];kk,c,c1=int(q.k_t33),q.cub_t33,q['c1.0'];figure(ax,q.id,x,y+.6,s)
            elif n>=8 and (j,k) in LIFE: q=OM.loc[LIFE[(j,k)]];kk,c,c1=int(q.k_t33),q.cub_t33,q['c1.0'];beast(ax,LIFE[(j,k)],x,y+.6,s)
            elif n>=8 and j==7: shape(ax,chair('O112502'),x,y+.6,s);kk,c,c1=k,CODE[k][int(np.argmax(PAIR[k]==TYP[(j,k)]))],None;c1=c
            else:
                drawn(ax,j,k,x,y,s*(.92 if j==0 else .96),hollow=False)
                if n>=8: few.append((KIND[j],k,n))
                continue
            if kk!=k or c1!=c or PAIR[k][IX[k][c]]!=TYP[(j,k)]: bad.append((j,k,'limbs',kk,'clear',c1==c,'pairs',int(PAIR[kk][IX[kk][c]]),'typical',TYP[(j,k)]))
            ax.text(x,y-s*.5-1.85,f'{n}',fontsize=6.4,ha='center',va='center',color=INK,zorder=4,bbox=dict(fc='white',ec='none',pad=.35))
    pickle.dump(C0,open(CACHE,'wb'));print('not typical or not clear:',bad,'| eight or more, but drawn grey:',few)
    figure(ax,D.id[67369],cx,Y[5],SZ[5])
    for k in range(6,13): ax.text(X(0,Y[k])-SZ[k]*.5-1.4,Y[k],f'{k}',fontsize=9.5,ha='right',va='center')
    ax.text(cx-9,Y[5]+.5,'5',fontsize=9.5,ha='right',va='center');ax.text(cx-12.2,Y[5]+.5,'limbs',fontsize=9.5,ha='right',va='center',style='italic')
    NAME=['rows\nonly','Ships','Goats','Four-legged\nanimals','Painted\nfigures','Other real\nanimals','Real\nmammals','Chairs','pairs\nonly'];PT=['0','1/9','1/3','1/2','1','1¾','3','8','∞']
    for j in range(9):
        x=X(j,31.6);c=INK if 0<j<8 else MID;ax.text(x,28.6,PT[j],fontsize=11 if j!=4 else 13,ha='center',va='center',fontweight='bold' if j==4 else 'normal',color=c);ax.text(x,25.2,NAME[j],fontsize=8.6,ha='center',va='top',linespacing=1.,color=c)
    ax.plot([X(0,31.6)-4,X(8,31.6)+4],[31.6]*2,color=INK,lw=.5);ax.text(X(0,31.6)-6.2,28.6,'a pair\nweighs',fontsize=8.6,ha='right',va='center',linespacing=.95,style='italic')
    sx=lambda v:X(0,31.6)+(X(8,31.6)-X(0,31.6))*v/100;ys=9.6;ax.plot([sx(0),sx(100)],[ys]*2,color=INK,lw=.7)
    for v in range(0,101,10): ax.plot([sx(v)]*2,[ys,ys-(1.6 if v%50==0 else 1.)],color=INK,lw=1.2 if v==50 else .6);ax.text(sx(v),ys-3.4,f'{v}',fontsize=8.4,ha='center',va='center',fontweight='bold' if v==50 else 'normal')
    for j in range(1,8):
        r=R[KIND[j]];v=r['long'];ax.plot([X(j,31.6),sx(v)],[17.6 if j not in (1,2,7) else 21.2,ys+1.6],color='#b5b5b5',lw=.5,zorder=1);ax.plot([sx(r['long_lo']),sx(r['long_hi'])],[ys]*2,color=INK,lw=2.6,solid_capstyle='butt',alpha=.28);ax.plot(sx(v),ys,'o',ms=4.6,mfc=INK,mec='white',mew=.6,zorder=5)
    ax.text(cx,2.4,'limbs in pairs, of 100, when the rule runs on',fontsize=8.6,ha='center',va='center',style='italic')
    fig.savefig('work/figs/globe.pdf');fig.savefig('work/figs/globe.png',dpi=150);print({KIND[j]:(round(WT[j],2),round(R[KIND[j]]['long'])) for j in range(1,8)})
