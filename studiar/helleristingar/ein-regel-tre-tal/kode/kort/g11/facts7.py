"""Rows found and rows by the count among real mammals and chairs, for the table at the back. Adds to g11/facts6.json"""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from coast_real import M,C,LAW,PAIR,K,ROW
F=json.load(open('g11/facts6.json'))
for n,q in (('real mammals',M),('chairs',C)):
    six=q[q.k==6];F[n]=dict(n=len(q),rows=int((q.pairs==2).sum()),count=round(float(sum((q.k==k).sum()*ROW[k] for k in K)),1),six=[int((six.pairs>2).sum()),len(six)]);print(n,F[n])
json.dump(F,open('g11/facts6.json','w'),indent=1)
