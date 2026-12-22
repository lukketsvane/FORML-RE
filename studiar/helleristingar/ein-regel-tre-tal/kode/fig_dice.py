"""Figures thrown by the rule, each beside a figure from the rocks that has the same form and every joint clear. Lines: thrown. Black: carved or painted."""
import sys,json;sys.path.insert(0,'work')
from base import *;from draw import *;from fig_grown import grow as thrown
from joblib import Parallel,delayed
P=[[48105,96076,76745,1255],[56206,5036,82760,52672],[75660,49212,41074,88892],[2224,63783,43812,71886],[97644,34685,50106,99467]];KS=[6,8,10,12]
def g(sd,k,m):
    f=thrown(sd,k,m)
    if f is None: return None
    w=np.ptp(np.vstack(f.hist),0);return k,m,sd,f.code(),min(w)/max(w)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');fn='work/dice_seeds.json';C=json.load(open(fn)) if os.path.exists(fn) and '--new' not in sys.argv else {}
    want={(r,c):(KS[c],float(r>2),D.cub_t33[P[r][c]]) for r in range(5) for c in range(4)}
    for (r,c),(k,m,f) in want.items(): x=D.loc[P[r][c]];assert x.k_t33==k and x['c1.0']==f==x['c1.5'],(r,c,P[r][c],x.k_t33,x['c1.5']==f,x['c1.0']==f)
    if len(C)<20:
        J=[(sd,k,0.) for k,n in ((6,300),(8,900),(10,3000),(12,9000)) for sd in range(n)]+[(sd,k,1.) for k in KS for sd in range(200)];R=[x for x in Parallel(4,batch_size=40)(delayed(g)(*j) for j in J) if x];C={}
        for (r,c),(k,m,f) in want.items():
            q=sorted([x for x in R if x[0]==k and x[1]==m and x[3]==f],key=lambda x:-x[4]);u=set(C.values());q=[x for x in q if x[2] not in u];print(r,c,k,'thrown with this form',len(q));C[f'{r}.{c}']=q[1 if r in(3,4) and len(q)>1 else 0][2] if q else None
        json.dump(C,open(fn,'w'))
    W_,H=141,112;fig=page(W_,H);ax=canvas(fig);cw=(W_-9)/4;rh=21.4;s=15.4
    for r in range(5):
        y=H-13.5-r*rh-(3.5 if r>2 else 0)
        for c,k in enumerate(KS):
            sd=C[f'{r}.{c}'];x=D.loc[P[r][c]]
            if sd is not None:
                f=thrown(sd,k,float(r>2));X=np.vstack(f.hist);lo,hi=X.min(0),X.max(0);z=s/(hi-lo).max()
                for L in f.hist: q=(L-(lo+hi)/2)*z+[9+c*cw+cw*.27,y];ax.plot(q[:,0],q[:,1],color=INK,lw=.9,solid_capstyle='round',solid_joinstyle='round')
            figure(ax,x.id,9+c*cw+cw*.75,y,s)
            if r==0: ax.text(9+(c+.5)*cw,H-1.2,f'{k} limbs',ha='center',va='top',fontsize=10)
    ax.text(2.2,H-13.5-rh,'anywhere',rotation=90,ha='center',va='center',fontsize=10);ax.text(2.2,H-13.5-3.5*rh-3.5,'again',rotation=90,ha='center',va='center',fontsize=10)
    fig.savefig('work/figs/dice.pdf');fig.savefig('work/figs/dice.png',dpi=150)
