"""More of the same: single steps with and without doubt, living goats with doubtful joints left open, extinct mammals, solid figures, drawings of known weight as they are read."""
import sys,json,pickle,glob;sys.path.insert(0,'work')
from openw import *
from trees import parse
o={}
def pairs(c): P=parse(c);return sum(1 for u in P if len(P[u])==3 and sum(len(P[v])==1 for v in P[u])==2)
T_=pd.DataFrame([s[:9] for s in pickle.load(open('work/o_sixth.pkl','rb'))],columns=['key','word','j','k','a','b','split','f1','f2']);T_['ca']=[pairs(c) for c in T_.a];T_['cb']=[pairs(c) for c in T_.b]
def steps(q,B=300,seed=1):
    L=(q.k-2*q.ca).to_numpy(float);O=2*q.k.to_numpy(float)-3-L;y=(q.cb>q.ca).to_numpy();G=2.**np.arange(-6,6,.02);P=G[:,None]*L/(G[:,None]*L+O);ll=np.where(L>0,np.log(np.maximum(P,1e-12))*y+np.log(np.maximum(1-P,1e-12))*~y,0.);u,h=np.unique(q.key,return_inverse=True);S=np.zeros((len(u),len(G)));np.add.at(S,h,ll.T);r=np.random.default_rng(seed);b=[G[(np.bincount(r.integers(len(u),size=len(u)),minlength=len(u))@S).argmax()] for _ in range(B)]
    return dict(n=len(q),sketches=len(u),words=int(q.word.nunique()),w=float(G[S.sum(0).argmax()]),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)))
print('steps from',sorted(T_.k.unique())[:4],'limbs');o['steps clear']=steps(T_[T_.f1]);o['steps all']=steps(T_);print('steps clear after',o['steps clear']);print('steps, doubtful too',o['steps all'])
E,M,C,S,Z=sets();ma=M[M.set.str.contains('mammal')].copy();print(M.columns.tolist())
CL=lambda q:q[q['c1.0']==q.cub_t33]
print('clear mammals',len(CL(ma)),say(fit(CL(ma),None)));name=[c for c in ('name','species','title','taxon','label') if c in M.columns];print(name)
json.dump(o,open('work/late2.json','w'),indent=1)
