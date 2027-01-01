"""A hundred pairs from one sheet, a hundred from two sheets of one place, a hundred from more than 1,000 km apart, two of a kind in each: people, goats, ships and other four-legged animals. Black: alike by the measure of test.py.
Drawn by lot as the test weighs them, with as many alike as in the whole database, the likest first. Every figure is turned as the measure turns it, its heavier half to the left. python deep/reach/fig_pairs.py [seed]"""
from lib import *
import json
import matplotlib.pyplot as plt
KINDS=['anthropomorph','hunter_warrior','caprid','bronze_age_ship','quadruped_other']
def pool(d,r,n=500):
    """pairs drawn as the test weighs them: a sheet counts as at most 12 figures of a kind"""
    la,lo=d.lat.to_numpy(),d.lon.to_numpy();G=d.groupby(['rock','mclass']).indices;S=[np.array(v) for v in G.values()];K=np.array([k[1] for k in G]);w=np.array([min(len(v),CAP) for v in S],float);cla=np.array([la[v[0]] for v in S]);clo=np.array([lo[v[0]] for v in S]);p=w*(w-1)/2;p/=p.sum();out=[[tuple(r.choice(S[s],2,replace=False)) for s in r.choice(len(S),n,p=p)]]
    I={k:np.flatnonzero(K==k) for k in KINDS};N={k:w[v].sum() for k,v in I.items()};M=max(N.values())
    for near in (True,False):
        o=[]
        while len(o)<n:
            s=r.choice(len(S),p=w/w.sum());i=I[K[s]];D=km(cla[s],clo[s],cla[i],clo[i]);W=np.where((i!=s)&((D<1) if near else (D>1000)),w[i],0);t=W.sum()
            if t==0 or r.random()>t/(N[K[s]] if not near else min(N[K[s]],2500)): continue
            u=i[r.choice(len(i),p=W/t)];o.append((r.choice(S[s]),r.choice(S[u])))
        out.append(o)
    return out
if __name__=='__main__':
    r=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0);d=pd.read_pickle('deep/reach/d.pkl');X=np.load('deep/reach/X.npy');T=nearest(d,X);k=(~d.id.isin(AVOID)&d.mclass.isin(KINDS)).to_numpy();d,X=d[k].reset_index(drop=True),X[k];m=d.mclass.to_numpy();also_atlas();L=json.load(open('deep/reach/outboth.json'))['look'];c=[round(100*L[j]) for j in (0,1,5)];side=look(d.iloc[:0])[0] if False else None
    W,H=141,178;f=page(W,H);ax=canvas(f);y=H;used=set();lab=('on one sheet','on two sheets of one place','more than 1\u2009000 km apart');cw,ch=W/10,5.43
    for q,(o,n,l) in enumerate(zip(pool(d,r),c,lab)):
        v=np.array([float(X[a]@X[b]) for a,b in o]);t=np.array([T[m[a]] for a,_ in o]);al=v>=t;print(l,'alike in the draw',al.mean().round(3),'shown',n,pd.Series(m[[a for a,_ in o]]).value_counts().to_dict());pick=[]
        for want,num in ((True,n),(False,100-n)):
            h=0
            for j in np.flatnonzero(al==want):
                a,b=o[j]
                if h==num: break
                if a in used or b in used: continue
                used|={a,b};pick.append((v[j]-t[j],a,b,want));h+=1
            assert h==num
        pick.sort(key=lambda x:-x[0]);ax.text(0,y-2.2,l,ha='left',va='center',fontsize=9.8);ax.text(W,y-2.2,f'{n} alike',ha='right',va='center',fontsize=9.8);y-=4.9
        for j,(_,a,b,want) in enumerate(pick):
            x0,yy=(j%10)*cw,y-ch*(j//10+.5)
            for i,x in ((a,x0+3.35),(b,x0+9.75)):
                P=outline(d.id[i]);z=np.vstack(P);s=min(6./np.ptp(z[:,0]),4.75/np.ptp(z[:,1]));g=X[i].reshape(20,20).sum(0);ar=np.array([area(p) for p in P]);cx=sum(area(p)*p.mean(0)[0] for p in P)/ar.sum() if abs(ar.sum())>1e-9 else 0
                left=float((g*(np.arange(20)-9.5)).sum());mir=None;P=[p*s for p in P]
                # the measure's own picture says which way it was turned
                import cv2
                def im(Q):
                    q=np.vstack(Q);lo=q.min(0);hi=q.max(0);kk=34/(hi-lo).max();oo=(40-(hi-lo)*kk)/2;M=np.zeros((40,40),np.uint8);cv2.fillPoly(M,[np.round((((c0-lo)*kk+oo)*[1,1])*16).astype(np.int32) for c0 in Q],1,cv2.LINE_8,4);return M.astype(np.float32)[::-1]
                A=im(P);B=im([p*[-1,1] for p in P]);G=X[i].reshape(20,20);bl=lambda M:cv2.GaussianBlur(M,(0,0),1.6)[::2,::2]
                if (bl(B)*G).sum()>(bl(A)*G).sum(): P=[p*[-1,1] for p in P]
                ax.add_patch(PathPatch(compound([p+[x,yy] for p in P]),facecolor=INK if want else '#b0b0b0',edgecolor='none',lw=0))
        y-=10*ch
    f.savefig('deep/reach/figs/pairs.pdf');f.savefig('deep/reach/figs/pairs.png',dpi=150)
