"""The five predictions again, with each design counted once in a city, and without the city that has most terraces. After the seals were broken. usage: house_once.py"""
import sys,os;sys.path.insert(0,'work');sys.path.insert(0,'work')
from houses import *
def show(n,q,P,mirrors=True):
    print('==',n,len(q),'plans');verdict(q,P)
    for u in ('terrace','flats','school','hospital','church','not known','ALL'):
        s=q if u=='ALL' else q[q.use==u];print(f'  {u:10s}',say(fit(s,'city',200)),end='');r=split(s.j.to_numpy(),200);a,b=r['joints'],r['strung'];print(f" | joints {1000*a['bits']:.0f} strung {1000*b['bits']:.1f} (p {b['p']:.3f}) share {100*a['bits']/max(a['bits']+max(b['bits'],0),1e-9):.1f}")
if __name__=='__main__':
    P=thrown();a=pd.read_parquet('city/twins_sealed.parquet');b=pd.read_parquet('city/twins_seen.parquet')
    show('sealed, every design once',a[~a.twin],P);show('sealed without Denver',a[a.city!='Denver'],P);show('all 54 cities, every design once',pd.concat([a[~a.twin],b[~b.twin]],ignore_index=True),P)
