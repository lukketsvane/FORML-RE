"""Sealed test 3. Reads the strokes of drawings 121-180 of every word, measures the habit in them, and predicts the finished forms of the carvings. Run once."""
import sys,json;sys.path.insert(0,'work')
from rows import *
from choice2 import run,sketches
from others import tree,strokes
from clearsteps_fn import alpha
from joblib import Parallel,delayed
sg=lambda x:1/(1+np.exp(-x));Lk=lambda m,b,p:np.prod(np.where(b==1,m+(1-m)*p,(1-m)*(1-p)))
def keep(w,d,q):
    if len(d)<3: return None
    try: N,E_,share=tree(strokes(d))
    except Exception: return None
    if len(E_)==0 or share<.98: return None
    n={}
    for a,b,_ in E_: n[a]=n.get(a,0)+1;n[b]=n.get(b,0)+1
    return (w,d,q) if sum(v==1 for v in n.values())>=5 else None
def known(A):
    A=A[A.known==1].copy();A['b']=[int(any(r[2] and r[4] for r in R)) for R in A.R];A['p']=[sum(r[2] for r in R)/len(R) for R in A.R];return A
def habit(A):
    G=[(g.b.values,g.p.values) for _,g in known(A).groupby('key')];one=minimize(lambda x:-sum(np.log(Lk(sg(x[0]),*g)) for g in G),[-1.],method='Nelder-Mead')
    two_=min((minimize(lambda x:-sum(np.log(sg(x[0])*Lk(sg(x[1]),*g)+(1-sg(x[0]))*Lk(0.,*g)) for g in G),s,method='Nelder-Mead',options=dict(maxiter=600)) for s in ([-1.,1.],[1.,0.],[0.,2.])),key=lambda r:r.fun);return dict(steps=int(sum(len(g[0]) for g in G)),sketches=len(G),w=float(sg(two_.x[0])),m1=float(sg(two_.x[1])),gain=float(one.fun-two_.fun))
if __name__=='__main__':
    f=sys.argv[1];pr=int(sys.argv[2]) if len(sys.argv)>2 else 4
    if f=='new':
        R=[x for x in Parallel(pr,batch_size=40)(delayed(keep)(*s) for s in sketches(60,120)) if x];A=run(R,pr);A.to_pickle('work/o_clear2.pkl');out='work/strict2.json'
    else: A=pd.concat([pd.read_pickle(q) for q in f.split(',')]).reset_index(drop=True);out='work/strict_seen.json'
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)];o={}
    for n,H,C in (('all',A,E),('1.0',A[A.clear10==1],E[E['c1.0']==E.cub_t33]),('1.5',A[A.clear15==1],E[E['c1.5']==E.cub_t33])):
        h=habit(H);O=tab(C);P=two(h['w'],h['m1']);o[n]=dict(h,alpha=alpha(H)[0],carvings=len(C),law=explained(O,LAW),from_strokes=explained(O,P),misplaced=misplaced(O,P),misplaced_law=misplaced(O,LAW))
    K=known(A).sort_values('j');S=[]
    for _,g in K.groupby('key'): b,p=g.b.values,g.p.values;S+=[(b[i-1],b[i],p[i]) for i in range(1,len(g))]
    S=np.array(S,float);o['after']={k:float((S[S[:,0]==s,1].mean()-S[S[:,0]==s,2].mean())/(1-S[S[:,0]==s,2].mean())) for s,k in ((0,'elsewhere'),(1,'beside'))}
    v=o['verdict']={'G the figure':o['all']['gain']>=5,'H it stays':o['after']['beside']>=2*o['after']['elsewhere'],'I anywhere, joints clear':all(.42<=o[c]['alpha']<=.55 for c in ('1.0','1.5')),'J strokes to stones':o['all']['from_strokes']>=.97,'K strict to strict':min(o['1.0']['from_strokes'],o['1.5']['from_strokes'])>=.95,'L half the misplaced':all(o[c]['misplaced']<=.5*o[c]['misplaced_law'] for c in ('all','1.0','1.5'))};o['verdict']={k:bool(x) for k,x in v.items()}
    json.dump(o,open(out,'w'),indent=1);print(json.dumps(o))
