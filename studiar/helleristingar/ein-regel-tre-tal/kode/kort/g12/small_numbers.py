"""The small numbers of the text that no other program prints. Page 44: how far the bodies lie from the count, up to six limbs broad and beyond. Page 46: the slimmest of the clear mammals. Page 79: outlines that the program has filled, against solid bodies. Page 80: the held share when whole books are picked, on places it had not seen, how far it misses, against a wide spread of weights, and the figures that are not rows."""
import sys,os,pickle;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured,Q
from geom import polys,raster
from skel2 import body
import cv2
PATHS=pickle.load(open('work/paths.pkl','rb'))
def filled(i):
    """the filled shape over the ink of the tracing: well above one if the figure is an outline"""
    cv2.setNumThreads(1);b=raster([c for s in PATHS[i][1:] for c in polys(s)],512);return float(body(b,2)[0].sum()/max(1,(b>0).sum()))
MU=np.arange(-2.6,.61,.1);SD=np.arange(.2,3.21,.1);SPREAD=np.exp(-(np.log(W)[None,None,:]-MU[:,None,None])**2/(2*SD[None,:,None]**2));SPREAD/=SPREAD.sum(2,keepdims=True);MIX=np.log(np.maximum(SPREAD@T,1e-300))
NOT=~ROW&(EACH>=8);REST=T*~ROW;REST=np.log(np.maximum(REST/np.maximum(np.stack([REST[:,SL[k]].sum(1) for k in K],1)[:,EACH-K[0]],1e-300),1e-300))
among=lambda X:W[np.argmax(REST[:,NOT]@X[NOT])]
def misses(X,p,B=2000):
    """how far the forms lie from p, and the share of B crowds dealt out by p that lie as far off or farther"""
    n=np.array([X[SL[k]].sum() for k in K])[EACH-K[0]]*p;far=lambda x:((x-n)**2/np.maximum(n,.5)).sum(-1);r=np.random.default_rng(3);d=np.concatenate([r.multinomial(int(X[SL[k]].sum()),p[SL[k]]/p[SL[k]].sum(),size=B) for k in K],1);return far(X),float((far(d)>=far(X)).mean())
if __name__=='__main__':
    M=measured(Q);M['row']=M.pairs==2;M['c']=[C[SL[k]][ROW[SL[k]]].sum() for k in M.k];say=lambda n,z:print(f'{n}: {len(z)} figures, {z.row.sum()} rows, by the count {z.c.sum():.0f}, {z.row.sum()-z.c.sum():+.0f}')
    for n,a,b in (('body 4.5 to 6 limbs broad',4.5,6),('body more than 6',6,1e9)): say(n,M[(M.B>a)&(M.B<=b)])
    z=M[M.B>4.5];z=z.assign(b=Parallel(4,batch_size=20)(delayed(filled)(i) for i in z.id));say('body more than 4.5, a filled outline',z[z.b>1.25]);say('body more than 4.5, solid',z[z.b<=1.25])
    if os.path.isdir('ext/phylopic'):
        from line_living import O,one
        O=O[O.set.str.contains('mammal')&(O['c1.0']==O.cub_t33)];print(f'clear mammals: {len(O)}, the slimmest body {np.nanmin([one(k) for k in O.key]):.2f} limbs broad')
    X=vec(E);z=np.log(np.maximum(C,1e-300))@X;f=fits(X);G,b=draws(E,'source');print(f"held {f['held']:.2f}, whole books picked anew {lim(b.held)}")
    G=np.array([vec(E.iloc[j]) for j in E.groupby('by').indices.values()]);r=np.random.default_rng(7);win=[]
    for _ in range(300): m=r.permutation(len(G))<len(G)//2;A,Z_=G[m].sum(0),G[~m].sum(0);win.append(BOTH[np.argmax(BOTH[:,ONE]@A),ONE]@Z_>LT[np.argmax(LT@A)]@Z_)
    print(f'on the half of the places it had not seen, held beats one weight in {sum(win)} of 300 lots')
    s=MIX@X;i,j=np.unravel_index(s.argmax(),s.shape);p=SPREAD[i,j];print(f"better than the count: one weight {f['gain_one']:.0f}, held {f['gain_held']:.0f}, a wide spread of weights {s.max()-z:.0f}");print('in the spread, share with a weight under .7, .7 to 1.4, above 1.4:',*[f'{p[(W>=a)&(W<c)].sum():.2f}' for a,c in ((0,.7),(.7,1.4),(1.4,1e9))])
    for n,q in (('held and the count',np.exp(BOTH[int(round(100*f['held'])),ONE])),('the spread',np.exp(MIX[i,j]))): a,c=misses(X,q);print(f'{n} misses by {a:.0f}; as far or farther in {c:.3f} of 2,000 crowds dealt out by it')
    b=[among(G[r.integers(len(G),size=len(G))].sum(0)) for _ in range(1000)];print(f'eight limbs or more and not a row, {int(X[NOT].sum())} figures: a fork weighs {among(X):.2f} ({lim(b)})')
