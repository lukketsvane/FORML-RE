"""What a pair weighs in people, when the books are left out where the name follows the outline (named.py)."""
import sys,json;sys.path.insert(0,'work')
from openw import *
CUT=set(json.load(open('work/named.json')));E,M,C,S,Z=sets();E['src']=E.source.astype(str);c=E.catalogue;br=E.src.str.contains('brandberg');t=~E.src.isin(CUT);cl=E['c1.0']==E.cub_t33;p=c=='anthropomorph';s=E.mclass=='anthropomorph';o={}
def put(n,q,B=400): o[n]=fit(q,'by',B);print(f'{n:52s}',say(o[n]),flush=True)
put('people, name by eye, joints open',E[p&t]);put('people, name by the outline, joints open',E[p&~t]);put('people, by eye, not Brandberg, joints open',E[p&t&~br]);put('people, by eye, Brandberg, joints open',E[p&t&br])
put('clear, names that stand',E[s&cl]);put('clear, names that stand, by eye',E[s&cl&t]);put('clear, names that stand, by the outline',E[s&cl&~t]);put('clear, the catalogue, by eye',E[p&cl&t]);put('clear, the catalogue, by the outline',E[p&cl&~t]);put('clear, the catalogue, all',E[p&cl])
put('clear, stand, by eye, not Brandberg',E[s&cl&t&~br]);put('clear, stand, not Brandberg',E[s&cl&~br]);put('painted, joints open',E[E.technique=='painting']);put('thrown, joints open',pd.concat(Z.values()).assign(by=lambda d:np.arange(len(d))));A=pd.concat(Z.values());A=A[A['c1.0']==A['read']];put('thrown, clear',A.assign(by=np.arange(len(A))))
json.dump(o,open('work/people2.json','w'),indent=1)
