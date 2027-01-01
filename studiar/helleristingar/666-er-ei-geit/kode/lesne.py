"""the answers of the two readers, from resultat/lesingar.csv to the form the pages use"""
import sys,re,pickle,collections;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from matula import *
import pandas as pd
def count(s):
    """'A.0 A.1 AB0 B.0 B.0' -> its number, or the word that stands there"""
    if not re.fullmatch(r'((\.\.\d+|[A-Z]\.\d+|[A-Z][A-Z]\d+)( |$))+',s): return s
    A=collections.defaultdict(list);k=0
    for t in s.split():
        p=t[0];n=int(t[2:])
        for j in range(n+1): k+=1;q=t[1] if j==n and t[1]!='.' else k;A[p].append(q);A[q].append(p);p=q
    if sum(map(len,A.values()))!=2*(len(A)-1): return 'ring?'
    seen={t[0]};st=[t[0]]
    while st:
        for w in A[st.pop()]:
            if w not in seen: seen.add(w);st.append(w)
    I={v:i for i,v in enumerate(A)};return name({I[v]:[I[w] for w in A[v]] for v in A})[0] if len(seen)==len(A) else 'loose?'
row={k:i for i,k in enumerate(pd.read_parquet(S+'work/D.parquet',columns=['id']).id)};Q=pd.read_csv(S+'resultat/lesingar.csv',keep_default_na=False)
for r,q in Q.groupby('runde'): pickle.dump({j:dict(i=row[i],a=(count(a),None),t=(count(b),None),al=a,tl=b,see=(x,y)) for j,(i,a,b,x,y) in enumerate(zip(q.id,q.lesar1,q.lesar2,q.ser1,q.ser2))},open(S+f'tal/blind{r+1}_read.pkl','wb'))
pickle.dump({row[i] for i in Q.id[Q.lodd==1]},open(S+'tal/lodd.pkl','wb'));print(len(Q),'answers to each reader')
