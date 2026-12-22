"""Figures grown by the rule, each beside a carving that has the same form. Line drawings: grown. Black: carved."""
import sys,json;sys.path.insert(0,'work')
from pick import *;from synth import stroke,resample,W;from form import canon
class Grow:
    def __init__(s,r,m):
        s.r=r;s.m=m;h=r.uniform(-.16,.16);x=np.linspace(-.5,.5,60);C=np.c_[x,h*(4*x*x-1)];s.E=[(C,0,1)];s.n=2;s.hist=[C];s.last=None
    def put(s,j,i,side,da,ln,b):
        C,u,v=s.E[j];m=len(C);p=C[i];g=C[min(i+1,m-1)]-C[max(i-1,0)];th=np.arctan2(g[1],g[0]);N=stroke(p,th+side*(np.pi/2+da),ln,b);far=np.hypot(*(N-p).T)>1.8*W
        if not far.any(): return False
        X=np.vstack([e[0] for e in s.E])
        if np.sqrt(((N[far][:,None]-X[None])**2).sum(-1)).min()<1.9*W: return False
        q,t=s.n,s.n+1;s.n+=2;s.E.pop(j);s.E+=[(C[:i+1],u,q),(C[i:],q,v),(N,q,t)];s.hist.append(N);s.last=dict(q=q,t=t,side=side,da=da,ln=ln,b=b);return True
    def add(s):
        r=s.r;again=s.last is not None and r.random()<s.m
        for _ in range(120):
            if again:
                S=[j for j,(C,u,v) in enumerate(s.E) if s.last['q'] in (u,v) and s.last['t'] not in (u,v)];j=S[r.integers(len(S))];C,u,v=s.E[j];l=np.hypot(*np.diff(C,axis=0).T).sum();n=max(8,int(l/.006));C=resample(C,n);s.E[j]=(C,u,v);d=int(round(3.*W/l*n))
                if d>=n-int(1.6*W/l*n)-1: continue
                i=d if u==s.last['q'] else n-1-d;a=s.last
                if s.put(j,i,a['side'],a['da']+r.normal(0,.05),a['ln']*np.exp(r.normal(0,.05)),a['b']): return True
            else:
                j=r.integers(len(s.E));C,u,v=s.E[j];l=np.hypot(*np.diff(C,axis=0).T).sum()
                if l<3.4*W: continue
                n=max(8,int(l/.006));C=resample(C,n);s.E[j]=(C,u,v);lo=int(np.ceil(1.6*W/l*n));i=int(r.integers(lo,max(lo+1,n-lo)))
                if s.put(j,i,r.choice([-1,1]),r.normal(0,.28),float(np.clip(r.lognormal(np.log(.24),.42),.1,.5)),r.normal(0,.22)): return True
        return False
    def code(s):
        A={}
        for _,u,v in s.E: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
        return canon(A)
def grow(seed,k,m):
    for t in range(40):
        f=Grow(np.random.default_rng([seed,t]),m)
        if all(f.add() for _ in range(k-2)): return f
if __name__=='__main__':
    U=table();U['clear']=(U['c1.0']==U.cub_t33)*1.+(U['c1.5']==U.cub_t33);ALL=U.copy();U=U[U.clear>=1].copy();U['score']+=U.clear*.8;ALL2=pd.read_parquet('work/D.parquet');ALL2['score']=1.;ROWS=[('anywhere',0.,0),('anywhere',0.,1),('anywhere',0.,2),('again',1.,3),('again',1.,4)];KS=[6,8,10,12]
    CH=json.load(open('work/grown_fix.json')) if os.path.exists('work/grown_fix.json') else {};W_,H=141,112;fig=page(W_,H);ax=canvas(fig);cw=(W_-9)/4;rh=21.4;s=15.2;used=set();log={}
    for r,(nm,m,z) in enumerate(ROWS):
        y=H-13.5-r*rh-(3.5 if m else 0)
        for c,k in enumerate(KS):
            best=None
            for sd in ([CH[f'{r}.{c}'][0]] if f'{r}.{c}' in CH else range(1000*z+100*c,1000*z+100*c+40)):
                f=grow(sd,k,m)
                if f is None: continue
                q=U[(U.k_t33==k)&(U.cub_t33==f.code())&~U.i.isin(used)].sort_values('score',ascending=False)
                if f'{r}.{c}' in CH and CH[f'{r}.{c}'][1]: q=ALL2[ALL2.i==CH[f'{r}.{c}'][1]];assert q.cub_t33.iloc[0]==f.code()
                if len(q)==0: continue
                v=q.score.iloc[0]+(1.2 if q.family.iloc[0] in('human','animal') and m==0 else 0)
                if best is None or v>best[0]: best=(v,sd,f,q.iloc[0])
            v,sd,f,x=best;used.add(x.i);log[f'{r}.{c}']=(sd,int(x.i));X0=9+c*cw+cw*.27;X=np.vstack(f.hist);lo,hi=X.min(0),X.max(0);z_=s/(hi-lo).max()
            for C in f.hist: P=(C-(lo+hi)/2)*z_+[X0,y];ax.plot(P[:,0],P[:,1],color=INK,lw=.9,solid_capstyle='round',solid_joinstyle='round')
            figure(ax,x.id,9+c*cw+cw*.74,y,s)
            if r==0: ax.text(9+(c+.5)*cw,H-1.2,f'{k} limbs',ha='center',va='top',fontsize=10)
            if '--id' in sys.argv: ax.text(9+c*cw,y+s/2+1,f'{r}.{c} seed {sd} {x.i} {x.family[:3]} {x.continent[:2]}',fontsize=4.4,color='#c00000')
    ax.text(2.2,H-13.5-rh,'anywhere',rotation=90,ha='center',va='center',fontsize=10);ax.text(2.2,H-13.5-3.5*rh-3.5,'again',rotation=90,ha='center',va='center',fontsize=10)
    fig.savefig('work/figs/grown.pdf');fig.savefig('work/figs/grown.png',dpi=150);json.dump(log,open('work/grown_pick.json','w'))
