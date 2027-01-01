"""how many of the tracings close a ring, by the plain reading?   python rings.py PART PARTS"""
import sys;p,n=int(sys.argv[1]),int(sys.argv[2]);S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode',S+'work'];sys.argv=['x']
import collections,pickle,re
from read3 import *
import pandas as pd
s=open(S+'kode/utval.py').read();exec('\n'.join(l for l in s.split('\n') if l.startswith(('OUT=','A='))))                                       # OUT and SCAN: what was left out
C=collections.Counter(read(mask(i))['why'] for i in [i for i in range(len(A)) if not SCAN[i] and i not in OUT][p::n]);pickle.dump((C,sum(not SCAN[i] for i in OUT)),open(S+f'tal/ringar_{p}.pkl','wb'));print(p,dict(C))
