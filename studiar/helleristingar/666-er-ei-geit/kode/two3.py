"""a drawing is taken as found when a tracing was given it by at least two of the three counts (program, two readers)"""
import sys;sys.argv=['x']
import os
from lib2 import *
NEV={26817,38554,38555,70272,38557,58820,38559,58821,38556,38562,59929,85414,58888}
RD_=collections.defaultdict(list)
for f in ('blind2_read','blind3_read','blind4_read','blind5_read','blind6_read','blind7_read','blind8_read','blind9_read','blind10_read'):
    for q in pickle.load(open(S+f'tal/{f}.pkl','rb')).values(): RD_[q['i']].append((q['a'][0],q['t'][0],q['a'][1],q['t'][1]))
T3=collections.defaultdict(dict)                                             # drawing name -> {row: 'all' | 'program+one' | 'readers'}
for i,l in RD_.items():
    if i in NEV: continue
    p=name_of(W[i]) if i in W else None;a,t=l[-1][:2]
    v=collections.Counter(int(z) for z in (p,a,t) if str(z).isdigit())
    if v:
        n,c=v.most_common(1)[0]
        if c>=2: T3[n][i]='all' if c==3 else ('readers' if a==t else 'program+one')
T3[1][37632]='all'
if __name__=='__main__':
    NM=[m for n in range(1,10) for m in sorted(name_of(k) for k in T[n])];e=[m for m in NM if m not in T3];print('95 rooms, empty',len(e),e)
    print('only by program and one reader',{m:T3[m] for m in NM if m in T3 and not any(v in('all','readers') for v in T3[m].values())})
    print('missing 1-100',[n for n in range(1,101) if name_of(code[n]) not in T3],'1-200',[n for n in range(1,201) if name_of(code[n]) not in T3])
    print('tracings with two of three',sum(map(len,T3.values())),'read in all',len(RD_),'drawings',len(T3))
    print('second or first guesses at the empty ones',[(i,l) for i,l in RD_.items() if any(str(z).isdigit() and int(z) in e for q in l for z in q)])
    F={m:feat(code[m]) for m in e};print({m:(F[m]['mostbent'],F[m]['joints']) for m in e})
