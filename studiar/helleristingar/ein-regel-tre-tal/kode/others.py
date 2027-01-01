"""The same measurement on shapes that are not rock art: organisms, random shapes, modern sketches, and sketches stroke by stroke."""
import sys,json,os,pickle,glob;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from final import measure,TAU,S,SIZE
from skel2 import Tree,body
from cubic import cubic,reading
from joblib import Parallel,delayed
PAD=8
def fitbox(m,size=SIZE,pad=PAD):
    ys,xs=np.nonzero(m);a=m[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8)*255;s=(size-2*pad)/max(a.shape);b=cv2.resize(a,(max(1,round(a.shape[1]*s)),max(1,round(a.shape[0]*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR);o=np.zeros((size,size),np.uint8);y=(size-b.shape[0])//2;x=(size-b.shape[1])//2;o[y:y+b.shape[0],x:x+b.shape[1]]=b>127;return o
def organism(f):
    im=cv2.imread(f,cv2.IMREAD_UNCHANGED)
    if im is None: return None
    a=im[...,3] if im.ndim==3 and im.shape[2]==4 else 255-(im if im.ndim==2 else cv2.cvtColor(im,cv2.COLOR_BGR2GRAY));m=a>127
    return fitbox(m) if m.sum()>=30 else None
def blobs(seed,q,sig,N=1024):
    r=np.random.default_rng(seed);f=cv2.GaussianBlur(r.normal(size=(N,N)).astype(np.float32),(0,0),sig);m=(f>np.quantile(f,1-q)).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4);out=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if x>0 and y>0 and x+w<N and y+h<N and max(w,h)>=8*sig: out.append(fitbox(l[y:y+h,x:x+w]==i))
    return out
def strokes(d,b=.03,frame=None):
    """drawing as ink at 512 px; frame keeps the scale of the finished drawing"""
    P=[np.c_[s[0],s[1]].astype(float) for s in d];X=np.vstack(P) if frame is None else frame;lo=X.min(0);w=np.ptp(X,0).max();w=max(w,1.);s=(S-b*S)/w;o=(SIZE-np.ptp(X,0)*s)/2;im=np.zeros((SIZE,SIZE),np.uint8)
    for p in P: cv2.polylines(im,[np.round(((p-lo)*s+o)*16).astype(np.int32)],False,1,max(3,int(round(b*S))),cv2.LINE_8,4)
    return im
def pack(r,**k): return dict(r,**k)
def tree(im):
    f,m,share,parts,h,_=body(im,2);t=Tree(f);t.prune(TAU*S,1.);ks=[u for u in t.inc if t.inc[u]];return np.array([[u,*t.N[u]] for u in ks],float),np.array([[e[0],e[1],e[2]] for e in t.E.values()],float),share
def limb_of(d,X):
    return None
def history(rec):
    """growth steps of one sketch: every stroke that adds exactly one limb, and where that limb went"""
    word,d=rec;F=np.vstack([np.c_[s[0],s[1]] for s in d]).astype(float);prev=None;out=[]
    for j in range(1,len(d)+1):
        try: N,E,share=tree(strokes(d[:j],frame=F))
        except Exception: prev=None;continue
        if len(E)==0 or share<.98: prev=None;continue
        A,_=cubic(N,E,np.random.default_rng(j));X={int(r[0]):r[1:3] for r in N};T=[u for u in A if len(A[u])==1];k=len(T);P=np.array([X[u] for u in T])
        if prev is not None and k==prev[0]+1 and prev[0]>=3:
            D=np.hypot(*(prev[1][:,None]-P[None]).transpose(2,0,1));near=D.argmin(1)
            if D.min(1).max()<.06*S and len(set(near))==prev[0]:
                t=T[(set(range(k))-set(near)).pop()];q=A[t][0];z=[v for v in A[q] if v!=t];out.append((word,j,len(d),prev[0],int(any(len(A[v])==1 for v in z)),float(np.hypot(*(X[t]-X.get(q,X[t])))/S)))
        prev=(k,P)
    return out
def finished(rec):
    word,d,key=rec
    try: r=measure(strokes(d));return pack(r,key=key,set=word)
    except Exception as e: return None
def sketches(per,skip=0):
    for f in sorted(glob.glob('ext/quickdraw/*.ndjson')):
        n=0
        for l in open(f):
            x=json.loads(l)
            if not x['recognized']: continue
            n+=1
            if n<=skip: continue
            yield x['word'],x['drawing'],x['key_id']
            if n>=skip+per: break
def safe(im,**k):
    try: return pack(measure(im),**k)
    except Exception: return None
def table(R,extra=()):
    import pandas as pd;o=[]
    for r in R:
        if r is None: continue
        m=r['m'][TAU];c,fk,ax,sp=reading(m['N'],m['E'],np.random.default_rng(len(o)));o.append(dict(share=r['share'],parts=r['parts'],holes=r['holes'],k=m['k'],cub=c,forks=fk,axes=ax,split=sp,maxr=r.get('maxr',np.nan),**{e:r.get(e) for e in ('key','set',*extra)}))
    return pd.DataFrame(o)
if __name__=='__main__':
    what=sys.argv[1];pr=int(sys.argv[2])
    if what=='organisms':
        M={}
        for f in ('meta.json','meta2.json','meta_plant.json'):
            for k,v in json.load(open('ext/phylopic/'+f)).items(): M.setdefault(k,dict(name=v['name'],set=set()))['set']|=set(v['set'])
        def one(k):
            im=organism(f'ext/phylopic/{k}.png') if os.path.exists(f'ext/phylopic/{k}.png') else None;return None if im is None else safe(im,key=k,set='|'.join(sorted(M[k]['set'])),name=M[k]['name'])
        R=Parallel(pr)(delayed(one)(k) for k in sorted(M))
    elif what=='random':
        def go(s,q,sig,n): return [safe(b,key=s,set=n) for b in blobs(s,q,sig)]
        R=sum(Parallel(pr)([delayed(go)(s,.49,12,'dense') for s in range(160)]+[delayed(go)(s,.45,12,'sparse') for s in range(160)]),[])
    elif what=='sketch': R=Parallel(pr,batch_size=40)(delayed(finished)(x) for x in sketches(int(sys.argv[3])))
    elif what=='fresh':
        A=set('ant bear bee bird camel cat cow crab crocodile dog dolphin dragon duck elephant fish flamingo frog giraffe hedgehog horse kangaroo lion lobster monkey mosquito mouse octopus owl panda parrot penguin pig rabbit raccoon rhinoceros scorpion shark sheep snail snake spider squirrel swan tiger whale zebra butterfly'.split())
        lo,hi=int(sys.argv[3]),int(sys.argv[4]);R=Parallel(pr,batch_size=40)(delayed(finished)(x) for x in sketches(hi-lo,lo) if x[0] in A);what=sys.argv[5]
    elif what=='history':
        import pandas as pd;T=pd.read_parquet('work/o_sketch.parquet');K=set(T[(T.k>=5)&(T.share>=.98)].key);H=Parallel(pr,batch_size=20)(delayed(history)((w,d)) for w,d,q in sketches(int(sys.argv[3])) if q in K and len(d)>=3);n=len(H);H=[(j,)+x for j,h in enumerate(H) for x in h];pickle.dump(H,open('work/o_history.pkl','wb'));print('sketches',n,'steps',len(H));sys.exit()
    R=[r for r in R if r];pickle.dump(R,open(f'work/o_{what}.pkl','wb'));T=table(R,('name',));T.to_parquet(f'work/o_{what}.parquet');print(what,len(T),T.k.describe().round(1).to_dict())
