import sys,re;sys.path.insert(0,'work')
from openw import *
E,M,C,S,Z=sets()
KIN=re.search(r"KIN=r'([^']*)'",open('work/fig_alive.py').read()).group(1);A=M[M.set.str.contains('mammal')&M.name.fillna('').str.contains(KIN,regex=True)].copy();A['clear']=A['c1.0']==A.cub_t33
# chance that each is a row, if the doubtful joints are settled by the count
row={k:int(np.flatnonzero(np.asarray(PAIR[k])==2)[0]) for k in range(6,13)}
def merged(k,i):
    A_=read(CODE[k][i]);I=[(u,v) for u in A_ for v in A_[u] if u<v and len(A_[u])>1 and len(A_[v])>1];o={}
    for s in range(len(I)+1):
        for S_ in combinations(I,s): c=(s,canon(merge(A_,S_)));o[c]=o.get(c,0)+1/comb(len(I),s)
    return o
MG={k:[merged(k,i) for i in range(len(CODE[k]))] for k in sorted(A.k_t33.unique())}
def prow(k,c):
    m=cn(c);s=[(LAW[k][i]*sum(v for (n,x),v in MG[k][i].items() if x==m)) for i in range(len(CODE[k]))];s=np.array(s);return s[row[k]]/s.sum()
A['row']=[prow(int(k),c) for k,c in zip(A.k_t33,A['c1.0'])];A['read']=[IX[k][c]==row[k] for k,c in zip(A.k_t33,A.cub_t33)];print(A[['name','k_t33','clear','read','row']].round(2).to_string());print('n',len(A),'clear',int(A.clear.sum()),'read as rows',int(A['read'].sum()),'rows with joints open',round(A.row.sum(),1),'the count',round(sum(LAW[k][row[k]] for k in A.k_t33),1),'weight',say(fit(A,None)))
CL=lambda q:q[q['c1.0']==q.cub_t33]
# drawings of known weight, clear, six to twelve limbs as read
cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked'];w=pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[]),columns=cols);print('thrown with known weights',len(w),'weights',sorted(w.al.unique()))
def wt(k,c): q=pd.DataFrame(dict(k_t33=k,c=c));q=q[q.k_t33.between(6,12)];q['j']=[KEY.get((int(a),cn(b)),-1) if isinstance(b,str) else -1 for a,b in zip(q.k_t33,q.c)];q=q[q.j>=0];return say(fit(q,None,200))
for a,q in w.groupby('al'):
    q=q[q.c10.notna()];z=q[q.c10==q['read']];print(f'asked {a:.3f}  drawn {wt(z.k,z["true"])} | read clear {wt(z.kr,z["read"])}')
P=pd.concat(Z.values());P=P[P['c1.0']==P['read']];six=P[P.k_t33==6];b=sum(PAIR[6][IX[6][c]]==3 for c in six['read']);print('six limbs thrown by the count, clear',len(six),'three pairs',b,'one in',round(len(six)/b,2))
