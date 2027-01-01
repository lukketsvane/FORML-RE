import sys;sys.path.insert(0,'work')
from strung2 import *
import glob
cols=['al','k','true','kr','read','c10','c15','c20','maxr','asked']
R=pd.read_pickle('work/more.pkl')[cols];cr=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=cols);W=pd.DataFrame(sum((list(pickle.load(open(f,'rb'))) for f in sorted(glob.glob('work/drawn_*.pkl'))),[]),columns=cols)
S=[(8,((3,1),(3,2),(4,2),(4,3))),(9,((3,1),(3,1),(3,1),(3,2),(3,2),(4,2))),(8,((3,0),(3,1),(3,1),(3,2),(3,2),(3,2))),(8,((3,1),(3,1),(3,2),(3,2),(4,2)))]
E=pd.read_pickle('work/E.pkl')
for name,A in (('count drawings',pd.concat([R,cr[cr.al==.5],W[W.al==1]])),('all drawings',pd.concat([R,cr,W])),('drawings w<.5',W[W.al<.5]),('drawings w>1',W[W.al>1])):
    A=A[A.c10.notna()];d,_=tab(A.kr,A.c10)
    for s in S: print(name,s,d[s].tolist() if d[s] is not None else None,'count',(PR[s]*(d[s].sum() if d[s] is not None else 0)).round(1).tolist())
