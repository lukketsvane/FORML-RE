"""which drawings with up to eight lines both blind readers have confirmed on a figure, and the numbers that belong to them"""
import sys;sys.argv=['x']
from lib2 import *
OK=collections.defaultdict(list)
for f in ('blind2_read','blind3_read','blind4_read','blind5_read','blind6_read','blind7_read'):
    for q in pickle.load(open(S+f'tal/{f}.pkl','rb')).values():
        if q['a'][0]==q['t'][0] and str(q['a'][0]).isdigit(): OK[int(q['a'][0])].append(q['i'])
NEV={26817,38554,38555,70272,38557,58820,38559,58821,38556,38562,59929,85414,58888}
OK={n:[i for i in l if i not in NEV] for n,l in OK.items()};OK={n:l for n,l in OK.items() if l};OK.setdefault(1,[37632])
NM={n:sorted(name_of(k) for k in T[n]) for n in range(1,10)}
if __name__=='__main__':
    for n in range(1,10): print(n-1,'lines',len(NM[n]),'confirmed',sum(m in OK for m in NM[n]),'empty',[m for m in NM[n] if m not in OK])
    e=[n for n in range(1,401) if name_of(code[n]) not in OK];print('numbers up to 400 whose drawing is not confirmed',e)
    print('confirmed of 1-100',sum(name_of(code[n]) in OK for n in range(1,101)),'1-200',sum(name_of(code[n]) in OK for n in range(1,201)),'confirmed drawings in all',len(OK),'figures',sum(map(len,OK.values())))
    tw={m:max(feat(code[m])['mostbent'],0) for l in NM.values() for m in l if m>1}
    print('most bent line of the empty rooms',{m:tw[m] for l in NM.values() for m in l if m not in OK});print('drawings with joints among the 95 holding a line that bends twice or more',sum(tw[m]>1 and feat(code[m])['joints']>0 for m in tw),'of them empty',sum(tw[m]>1 and feat(code[m])['joints']>0 and m not in OK for m in tw),'; the others',sum(not(tw[m]>1 and feat(code[m])['joints']>0) for m in tw),'empty',sum(not(tw[m]>1 and feat(code[m])['joints']>0) and m not in OK for m in tw))
