"""Drawings lo+1 to hi of every word: finished forms, then every single step. usage: fresh2.py <lo> <hi> <processes>"""
import sys;sys.path.insert(0,'work')
from others import *;import choice
if __name__=='__main__':
    lo,hi,pr=(int(x) for x in sys.argv[1:4]);R=Parallel(pr,batch_size=40)(delayed(finished)(x) for x in sketches(hi-lo,lo));T=table([r for r in R if r],('name',));T.to_parquet('work/o_new.parquet')
    K=set(T[(T.k>=5)&(T.share>=.98)].key);H=choice.run([(w,d,q) for w,d,q in sketches(hi-lo,lo) if q in K and len(d)>=3],pr);H.to_pickle('work/o_new_steps.pkl');print('done',len(T),'drawings',len(H),'steps')
