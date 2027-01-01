import sys;sys.path.insert(0,'work')
from openw import *
import pickle,glob
E,M,C,S,Z=sets();CL=E[E['c1.0']==E.cub_t33].copy()
sol=(CL.share>=.97)&(CL.ink/CL.area>=.95)&(CL.holes<=1)&(CL.rough<1.12);print('solid',sol.sum())
for n,q in (('ships',CL.mclass=='bronze_age_ship'),('goats',CL.mclass=='caprid'),('four',CL.mclass=='quadruped_other'),('people',CL.mclass=='anthropomorph'),('painted',CL.technique=='painting'),('all',CL.k_t33>0)): print(n,'solid',say(fit(CL[sol&q],None)),'| rest',say(fit(CL[~sol&q],None)))
