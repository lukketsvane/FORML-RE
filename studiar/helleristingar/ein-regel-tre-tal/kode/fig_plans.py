"""How architects string their wings. Every plan whose joints could be strung both with and without a mirror, close joints left open, and every drawing counted once in its city (house_twins.py). Above, the same joints strung in two ways. In the field, all of them, grey without and black with; the mark stands where the count has it. usage: fig_plans.py seen|sealed [seed]"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import pandas as pd
import city as C
from houses import *
from fig_alive import *
from fig_people import solid
from strung2 import S0,PR,KEY,cn
import cut,mlib
FORMS=['(((()())()())((()())())())','(((()())())((()())())()())'];SEEDS=[int(x) for x in (sys.argv[3:5] if len(sys.argv)>4 else (294,84))]
GREY='#9d9d9d'
def plans(A):
    """plans with a choice, whether strung with a mirror, and the chance of one by the count"""
    q=pd.read_parquet(f'city/twins_{A}.parquet');q=q[~q.twin].copy();q['q']=[KEY.get((int(k),cn(c))) for k,c in zip(q.k_t33,q['c1.0'])];q=q[q.q.notna()].copy();q['s']=[x[0] for x in q.q];q['form']=[x[1] for x in q.q];q=q[q.s.map(lambda s:s in PR)].copy()
    z={s:np.array([x[0] for x in S0[s]],float) for s in set(q.s)};z={s:v>v.min()+1e-9 for s,v in z.items()};q=q[q.s.map(lambda s:bool(z[s].any()))].copy();q['mirror']=[bool(z[s][j]) for s,j in zip(q.s,q.form)];q['chance']=[float(np.asarray(PR[s])[z[s]].sum()) for s in q.s];return q
XY={}
def outline(c,i):
    if c not in XY: XY[c]={r['id']:np.asarray(r['xy'],float) for r in pickle.load(open(f'city/read/{c}.pkl','rb'))['read']}
    q=XY[c][i];(_,_),(w,h),a=cv2.minAreaRect(q.astype(np.float32));a=np.radians(a if w>=h else a+90);x,y=np.cos(a),np.sin(a);return q@np.array([[x,-y],[y,x]])
if __name__=='__main__':
    A=sys.argv[1] if len(sys.argv)>1 else 'seen';SD=int(sys.argv[2]) if len(sys.argv)>2 else 1;q=plans(A);n=len(q);e=q.chance.sum();print('plans with a choice',n,'with a mirror',int(q.mirror.sum()),'by the count',round(e,1),'spread',round(np.sqrt((q.chance*(1-q.chance)).sum()),1),'sets',q.s.nunique())
    if '-n' in sys.argv: sys.exit()
    W,H=141,149;fig=page(W,H);ax=canvas(fig);q=q.sample(frac=1,random_state=SD)
    # above: the same joints strung without a mirror and with one
    for m,(x,c,t,col) in enumerate(((W*.265,FORMS[0],'without a mirror',GREY),(W*.765,FORMS[1],'with a mirror',INK))):
        gen=np.random.default_rng(SEEDS[m]);z=cut.lay(mlib.read(c),gen,spread=1.1,tries=500,w=(.045,.05),bend=.22,shape=1.1);P,*_=cut.trace(z[0],z[1],gen,rough=1.2);X=np.vstack(P);u,d,v=np.linalg.svd(X-X.mean(0),full_matrices=False);P=[(p-X.mean(0))@v.T for p in P];X=np.vstack(P)
        ax.add_patch(PathPatch(cut.path([(p-(X.min(0)+X.max(0))/2)*44/np.ptp(X,0)[0]+[x,H-11.5] for p in P]),facecolor=col,edgecolor='none'))
    y0=H-31;D0,D1=q[~q.mirror],q[q.mirror];R=10;cols=-(-n//R);cw=W/cols;rh=y0/R;k=0
    for D_,col in ((D0,GREY),(D1,INK)):
        for _,f in D_.iterrows():
            c,row=divmod(k,R);k+=1;P=outline(f.city,f.id);lo,hi=P.min(0),P.max(0);s=min(cw*.88/(hi-lo)[0],rh*.86/(hi-lo)[1]);ax.add_patch(PathPatch(solid([(P-(lo+hi)/2)*s+[(c+.5)*cw,y0-(row+.5)*rh]]),facecolor=col,edgecolor='none'))
    h=W*(1-e/n);ax.plot([h,h],[y0+.3,y0+2.6],color=INK,lw=.7);ax.text(W*.265,y0+3.4,f'{len(D0)} without a mirror',fontsize=8.8,ha='center',va='baseline');ax.text(W*.765,y0+3.4,f'{len(D1)} with a mirror',fontsize=8.8,ha='center',va='baseline')
    print('grid',R,cols,'foot',round(y0-R*rh,1));fig.savefig('work/figs/plans.pdf');fig.savefig('work/figs/plans.png',dpi=130)
