"""One in seven, one in nine. Two limbs of each figure are black, drawn by lot. The columns are as high as the number of figures one has to look at to meet one where the two come from one joint (at the foot).
Left, people with six to twelve limbs; right, ships. The thin line is the count: 7, 9, 11, 13, 15, 17, 19. usage: odd.py [seed]"""
import sys;sys.path[:0]=['work','v11']
import coast
from coast import *
from fig_alive import *
from matplotlib.collections import LineCollection
PEOPLE,SHIPS=coast.P,coast.S
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 2;CACHE='v11/limbs2.pkl';_C=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else {}
def limbs(f):
    """outline, limbs (path and half breadth, all in one frame with the longest side 1) and which of them share a joint"""
    if f not in _C:
        im=photo(f);t=Tree(body(im,2)[0]);t.prune(TAU*S,1.);a=np.pad(np.asarray(im)>0,12).astype(np.uint8);C=[z[:,0].astype(float) for z in cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(z)>24];X=np.vstack(C);lo,hi=X.min(0),X.max(0);c=(lo+hi)/2;w=(hi-lo).max();A={}
        for u,v,L,p in t.E.values(): A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
        T=[];sc=1/w
        for u,v,L,p in t.E.values():
            tip=u if len(A[u])==1 else v if len(A[v])==1 else None
            if tip is None: continue
            p=np.asarray(p,float);p=p if tip==v else p[::-1];T.append((v if tip==u else u,(p[:,:2]-c)*sc*[1,-1],p[:,2]*sc if p.shape[1]>2 else None))
        _C[f]=([(z-c)*sc*[1,-1] for z in C],T)
    return _C[f]
def pick(q,n,want,rng,taken):
    """n figures by lot, and two limbs of each by lot, given that they meet (want) or not"""
    o=[]
    for f in q.sample(frac=1,random_state=int(rng.integers(1e6))).id:
        if f in taken: continue
        P,T=limbs(f);J=[(a,b) for a in range(len(T)) for b in range(a) if (T[a][0]==T[b][0])==want]
        if not J: continue
        taken.add(f);o.append((f,J[int(rng.integers(len(J)))]))
        if len(o)==n: return o
    raise SystemExit('too few')
def put(ax,f,two,x,y,w,h):
    P,T=limbs(f);X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(w/(hi-lo)[0],h/(hi-lo)[1]);o=(lo+hi)/2;tr=lambda p:(p-o)*s+[x,y]
    clip=PathPatch(compound([tr(p) for p in P]),facecolor='#bdbdbd',edgecolor='none',zorder=3);ax.add_patch(clip)
    for j in two:
        p=tr(T[j][1]);r=T[j][2]*s if T[j][2] is not None else np.full(len(p),.02*s);a=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];b=min(r[0],.55*a[-1]);k0=int(np.searchsorted(a,b));p,r=p[k0:],r[k0:].copy();r=np.minimum(r,1.15*np.median(r[len(r)//4:]) if len(r)>7 else r);m=max(1,len(p)//60);p,r=p[::m],r[::m]    # from the edge of the body on, not from the middle of it
        seg=np.stack([p[:-1],p[1:]],1);ax.add_collection(LineCollection(seg,colors=INK,linewidths=np.maximum(2.25*(r[:-1]+r[1:])/2*72/25.4*1.02,.75),capstyle='round',zorder=5))
if __name__=='__main__':
    from base import *
    from weight import PAIR,IX
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['k']=E.k_t33.astype(int);E['pairs']=[int(PAIR[k][IX[k][c]]) for k,c in zip(E.k,E.cub_t33)];m=E.mclass.str.replace(' ?','',regex=False)
    AP,AS=E[m.isin(['anthropomorph','hunter_warrior'])],E[m=='bronze_age_ship'];one=lambda q:{k:len(q[q.k==k])*k*(k-1)/2/q[q.k==k].pairs.sum() for k in K};OP,OS=one(AP),one(AS);print(len(AP),{k:round(v,1) for k,v in OP.items()},len(AS),{k:round(v,1) for k,v in OS.items()})
    clear=lambda A,B:pd.concat([B,A[(A['c1.0']==A.cub_t33)&~A.id.isin(B.id)]])
    rng=np.random.default_rng(SEED);W0=141.;GAP=6.;cw=(W0-GAP)/14;ch=7.;FOOT=13.;G=2.6;H0=FOOT+G+26*ch+.6;fig=page(W0,H0);ax=canvas(fig)
    for side,(A,B,O,x0,t) in enumerate(((AP,PEOPLE,OP,0,'People'),(AS,SHIPS,OS,7*cw+GAP,'Ships'))):
        taken=set()
        for c,k in enumerate(K):
            n=int(round(O[k]));z=B[B.k==k];z=z if len(z)>=n+4 else clear(A[A.k==k],z);x=x0+(c+.5)*cw
            for i,(f,t2) in enumerate(pick(z,1,True,rng,taken)+pick(z,n-1,False,rng,taken)): put(ax,f,t2,x,FOOT+(i+.5)*ch+(G if i else 0),cw*.9,ch*.88)
            ax.text(x,FOOT-1.6,f'{O[k]:.1f}',fontsize=11,ha='center',va='top');ax.text(x,FOOT-7.2,str(k),fontsize=9.5,ha='center',va='top',color='#777777')
        ax.plot([x0,x0+7*cw],[FOOT+ch+G/2]*2,color='#8a8a8a',lw=.45);V=[]
        for c,k in enumerate(K): V+=[(x0+c*cw,FOOT+G+(2*k-5)*ch),(x0+(c+1)*cw,FOOT+G+(2*k-5)*ch)]
        V=np.array(V);ax.plot(V[:,0],V[:,1],color='white',lw=3.,zorder=7,solid_joinstyle='miter');ax.plot(V[:,0],V[:,1],color=INK,lw=1.,zorder=8,solid_joinstyle='miter');ax.text(x0+.3,H0-1,t,fontsize=13,va='top')
    pickle.dump(_C,open(CACHE,'wb'));save(fig,'odd',120)
