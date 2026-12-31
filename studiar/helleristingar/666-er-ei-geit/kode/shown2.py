"""every number that is printed beside a figure: how many of the three counts gave it"""
import sys;sys.argv=['x']
import os,two3
from lib2 import *
T3=two3.T3
import p20,p19,p16,p10,p06,p03,p05,p04
P=collections.OrderedDict()
def add(tag,l):
    for n,i in l: P.setdefault((name_of(code[n]) if n<len(code) else n,i),set()).add(tag)
add(20,[(n,i) for n,i,_ in p20.POSE]);add(19,[(n,i) for _,n,i,_ in p19.LET]);add(16,[(a[0],a[1]) for a in p16.TW]);add(10,list(p10.ROOM.items()));add(6,list(p06.PICK.items()));add(3,list(p03.PUT.items()))
add(17,[(182,i) for i in (46751,66569,87285,70795,80894)]);add(9,[(12,46146),(78,77590),(156,4329),(6,62050)]);add(2,[(56,44611)]);add(8,[(666,5090),(666,50987)]);add(23,[(666,24341)]);add(24,[(64,66711),(48,72640)]);add(22,[(392498,23518)])
print('p05',getattr(p05,'STEP',None))
if hasattr(p05,'STEP'):
    try: add(5,[(a[0],a[1]) for a in p05.STEP])
    except Exception as e: print('p05?',e)
bad=[(k,sorted(v)) for k,v in P.items() if k[1] not in T3.get(k[0],{})];print('pairs',len(P),'tracings',len({i for _,i in P}),'without two of three:',bad)
c=collections.Counter(T3[k[0]][k[1]] for k in P if k[1] in T3.get(k[0],{}));print(c)
print('program+one:',[(k,sorted(v)) for k,v in P.items() if T3.get(k[0],{}).get(k[1])=='program+one'])
