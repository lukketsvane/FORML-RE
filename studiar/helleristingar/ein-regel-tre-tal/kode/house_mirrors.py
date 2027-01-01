"""Do architects like symmetry in the way limbs are joined? Plans with the same limbs and the same joints, close joints left open: how common is a mirror, where the count says half. usage: house_mirrors.py seen|sealed"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import pandas as pd
from a26_clean import test
q=pd.read_parquet(f'city/houses_{sys.argv[1]}.parquet').reset_index(drop=True);print(q.columns.tolist(),len(q))
for n,z in [('all plans',q),('clear',q[q.clear]),('all but terraces',q[q.use!='terrace'])]+[(u,q[q.use==u]) for u in ('terrace','flats','school','hospital','church','office','not known')]:
    try: test(n,z.k_t33.astype(int).tolist(),z['c1.0'].tolist(),z.city.tolist() if n in ('all plans','clear','all but terraces') else list(range(len(z))),B=200)
    except Exception as e: print(n,'none',type(e).__name__,str(e)[:80])
