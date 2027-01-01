"""The two readers' letters, laid beside the catalogue's names. Input: the readers' sheets as json (rows of ten letters)."""
import sys,json;sys.path.insert(0,'work')
import pandas as pd,numpy as np
def load(path):
    R=json.load(open(path));out={}
    for r in R:
        for s in r['sheets'] or []:
            t=''.join(s['rows']);assert len(t)==80,(r['reader'],s['sheet'],len(t));out.setdefault(r['reader'],{})[s['sheet']]=t
    return out
if __name__=='__main__':
    Q=pd.read_csv('work/names/order.csv',index_col=0);L=load('work/names/readings.json')
    for r in ('A','B'):
        m=[s for s in range(80) if s not in L[r]];print('reader',r,'sheets',len(L[r]),'missing',m);Q[r]=[L[r].get(i//80,'-'*80)[i%80] for i in range(len(Q))]
    print('blank',(Q.A=='-').sum(),(Q.B=='-').sum());print('agree',round((Q.A==Q.B).mean(),3));print(pd.crosstab(Q.A,Q.B).to_string())
    for r in ('A','B'): print(pd.crosstab(Q.mclass,Q[r],normalize='index').round(2).to_string())
    Q.to_csv('work/names/read.csv')
    P=Q[Q.mclass=='anthropomorph'];print(P.groupby('country').apply(lambda q:pd.Series(dict(n=len(q),A=(q.A=='P').mean(),B=(q.B=='P').mean(),both=((q.A=='P')&(q.B=='P')).mean())),include_groups=False).sort_values('n',ascending=False).round(2).head(12).to_string())
