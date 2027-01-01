"""The plain counts that the section on houses needs. usage: house_facts.py seen|sealed"""
import sys,re;import pandas as pd
A=sys.argv[1];q=pd.read_parquet(f'city/houses_{A}.parquet');C=sorted(q.city.unique());L={m[1]:tuple(map(int,m.groups()[1:])) for l in open('city/read_open.log') for m in [re.match(r'(\S+) buildings (\d+) four limbs or more (\d+) six to twelve (\d+) clear (\d+)',l)] if m}
N=open('city/unseen.txt').read().split() if A=='sealed' else [c for c in open('city/open.txt').read().split() if c not in open('city/unseen.txt').read().split()]
print(A,'cities',len(N),'in the log',sum(c in L for c in N),'with plans',len(C),'| buildings',sum(L[c][0] for c in N if c in L),'| four or more',sum(L[c][1] for c in N if c in L),'| six to twelve',sum(L[c][2] for c in N if c in L))
u=q.use.value_counts();print('plans',len(q),'clear',int(q.clear.sum()),'| use known',int((q.use!='not known').sum()),'share',round(float((q.use!='not known').mean()),3));print(pd.DataFrame(dict(all=u,clear=q[q.clear].use.value_counts(),cities=q.groupby('use').city.nunique())).fillna(0).astype(int).to_string())
print('terraces by city',q[q.use=='terrace'].city.value_counts().head(8).to_dict());print('schools by city',q[q.use=='school'].city.value_counts().head(8).to_dict());print('plans by city',q.city.value_counts().to_dict());print('limbs',q.k_t33.value_counts().sort_index().to_dict())
