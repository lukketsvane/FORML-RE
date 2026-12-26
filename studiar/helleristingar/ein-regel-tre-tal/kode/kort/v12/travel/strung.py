"""The same pieces, strung in the ways they fit. Above, five pieces and their three strings; in the field, every figure from rock that is made of these five; below, the next five sets of pieces, found and by the count.
As work/fig_strung.py down to the field; the foot has labels, larger numbers, and a thin line under the forms that are made of the same pieces. usage: strung.py"""
import sys;sys.path.insert(0,'work');pass
from draw import *
import cut,mlib,pickle
from strung2 import S0,PR,KEY,cn
from fig_people import light,solid
import pandas as pd
GREY='#9d9d9d';W=141;H=184;fig=page(W,H);ax=canvas(fig);SD=int(sys.argv[1]) if len(sys.argv)>1 else 4;r=np.random.default_rng(SD)
def bow(a,l,b,n=16): t=np.linspace(0,1,n)[:,None];d=np.array([np.cos(a),np.sin(a)]);return d*l*t+np.array([-d[1],d[0]])*b*l*t*(1-t)
def limb(a): return bow(np.radians(a+r.normal(0,9)),r.uniform(.62,.9),r.normal(0,.35))
def body(l): return bow(0,l,r.normal(0,.12))
def piece(k):
    if k=='Y': b=body(.42);return b,[b[-1]+limb(48),b[-1]+limb(-46)],None
    b=body(.92);j=b[len(b)//2];return b,[j+limb(x) for x in {'T':(88,),'t':(-88,),'+':(84,-92)}[k]],None
KIT={n:piece(k) for n,k in (('L','Y'),('a','T'),('b','t'),('x','+'),('R','Y'))}
def turned(P,a,o): R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);return [p@R.T+o for p in P]
def string(order,gap=0.,wave=0.):
    """the pieces one after another; returns the lines to draw, piece by piece"""
    o=np.zeros(2);out=[];h=0.
    for i,n in enumerate(order):
        b,l,_=KIT[n];h=wave*[1,-1,1,-1,1][i]
        if n=='L': q=[p*[-1,1] for p in [b]+l];e=b[-1]*0;S=[p+[b[-1][0],0] for p in q];S=turned(S,h,o);o=S[0][0]
        else: S=turned([b]+l,h,o);o=S[0][-1]
        out.append(S);o=o+[gap,0]
    return out
def ink(parts,cx,cy,unit,color,s,together=True):
    G=[sum(parts,[])] if together else parts;X=np.vstack([p for g in G for p in g]);c=(X.min(0)+X.max(0))/2
    for i,g in enumerate(G):
        Y=np.vstack(g);m=(Y.min(0)+Y.max(0))/2;w=np.ptp(Y,0).max()+.17;P,*_=cut.trace([(0,0,p) for p in g],.13,np.random.default_rng(100*s+i),N=700,rough=1.25,frame=(m,w))
        ax.add_patch(PathPatch(cut.path([p*w*unit+(m-c)*unit+[cx,cy] for p in P]),facecolor=color,edgecolor='none',lw=0,zorder=3))
U=8.6;ink(string('Laxb'.replace('x','x')+'R',gap=.42),W/2,H-9.5,U,INK,1,together=False)
for i,(o,c) in enumerate((('Lxab'+'R',GREY),('Laxb'+'R',INK),('Labx'+'R',GREY))): ink(string(o,wave=.12),W*(i+.5)/3,H-30,U,c,(2,3,8)[i])
E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(6,12)].copy();E['q']=[KEY.get((int(k),cn(c))) for k,c in zip(E.k_t33,E['c1.0'])];E=E[E.q.notna()];E['s']=[q[0] for q in E.q];E['j']=[q[1] for q in E.q];E=E[E.s.map(lambda s:s in PR)];top=E.s.value_counts();s0=top.index[0]
q=E[E.s==s0].sample(frac=1,random_state=3);mid=int(np.argmin(PR[s0]));A,B=q[q.j!=mid],q[q.j==mid];R=25;ca,cb=-(-len(A)//R),-(-len(B)//R);cw=W/(ca+cb);y0=H-47;rh=(y0-29)/R
for D_,c0,col in ((A,0,GREY),(B,ca,INK)):
    for k in range(len(D_)):
        c,row=divmod(k,R);P=light(D_.iloc[k].id,.005,.0003);X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(cw*.95/(hi-lo)[0],rh*.93/(hi-lo)[1]);ax.add_patch(PathPatch(solid([(p-(lo+hi)/2)*s+[(c0+c+.5)*cw,y0-(row+.5)*rh] for p in P]),facecolor=col,edgecolor='none'))
h=cw*len(q)*2/3/R;ax.plot([h,h],[y0+.2,y0+2.2],color=INK,lw=.6,zorder=6);ax.text(ca*cw/2,y0+3.2,f'{len(A)} with the crossing beside an end',fontsize=8.8,ha='center',va='baseline');ax.text(W,y0+3.2,f'{len(B)} with it in the middle',fontsize=8.8,ha='right',va='baseline')
F=[(s,j) for s in top.index[1:6] for j in range(len(PR[s]))];LEFT=17.6;g=5.3;SIZE=8.4;cw=(W-LEFT-g*4)/len(F);x=LEFT;FY,CY,RY=8.6,3.9,14.1;PALE='#6f6f6f';edge={}
ax.text(0,FY,'found',fontsize=9,ha='left',va='baseline',style='italic');ax.text(0,CY,'by the count',fontsize=9,ha='left',va='baseline',style='italic',color=PALE)
for n,(s,j) in enumerate(F):
    if n and F[n-1][0]!=s: x+=g
    d=E[E.s==s];f=(d.j==j).sum();c=PR[s][j]*len(d);gen=np.random.default_rng(31+n);z=cut.lay(mlib.read(S0[s][j][1]),gen,spread=1.1,tries=500,w=(.045,.05),bend=.22,shape=1.1);P,*_=cut.trace(z[0],z[1],gen,rough=1.2);ax.add_patch(PathPatch(cut.path([p*SIZE+[x+cw/2,20.3] for p in P]),facecolor=INK,edgecolor='none'))
    ax.text(x+cw/2,FY,f'{f}',fontsize=9,ha='center',va='baseline');ax.text(x+cw/2,CY,f'{c:.0f}',fontsize=9,ha='center',va='baseline',color=PALE,style='italic');edge.setdefault(s,[x,x])[1]=x+cw;x+=cw
for a,b in edge.values(): ax.plot([a+.4,b-.4],[RY]*2,color=INK,lw=.45,solid_capstyle='butt')
print('right edge',x,'a form has %.2f mm'%cw)
print(len(q),len(A),len(B),[(len(E[E.s==s]),[int((E[E.s==s].j==j).sum()) for j in range(len(PR[s]))],(PR[s]*len(E[E.s==s])).round(1).tolist()) for s in top.index[1:6]])
fig.savefig('v12/travel/strung_full.pdf')
import subprocess;subprocess.run([sys.executable,'g12/thin.py','v12/travel/strung_full.pdf','g12/new/strung.pdf'],check=True)
