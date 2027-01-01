"""The two rules that Stiny and Gips (1978, 200) found all of Palladio's villas to keep, held up against the count.
1. Any part of a room that extends from one exterior wall to the opposite exterior wall must lie along the north-south axis of symmetry.
2. The exterior rooms cut by that axis must be as large as any other rooms, the size of a room being the number of grid cells it contains.
They print that 57 of the 210 plans on the grid of 5 by 3, and 3 of the 20 on the grid of 3 by 3, keep both."""
import sys,json;sys.path.insert(0,'palladio')
from villas2 import *
def rooms(P,m,n):
    """the rooms of the whole plan: those on the axis once, the others on both sides"""
    o=[]
    for x in P:
        y={(r,2*m-c) for r,c in x}
        if any(c==m for _,c in x): o.append(set(x)|y)
        else: o+=[set(x),y]
    return o
def rule1(P,m,n):
    for x in rooms(P,m,n):
        if any(all((r,c) in x for c in range(2*m+1)) for r in range(n)): return False
        if any(all((r,c) in x for r in range(n)) for c in range(2*m+1) if c!=m): return False
    return True
def rule2(P,m,n):
    R=rooms(P,m,n);end=lambda x:(0,m) in x or (n-1,m) in x
    return min(len(x) for x in R if end(x))>=max((len(x) for x in R if not end(x)),default=0)
def product(ps):
    p=1.
    for x in ps: p*=x
    return p
if __name__=='__main__':
    for a,b,want in ((1,3,3),(2,3,57)):
        E=derive(a,b);k=sum(rule1(P,a,b) and rule2(P,a,b) for P in E);print(f'{2*a+1} x {b}: rule 1 {sum(rule1(P,a,b) for P in E)}, rule 2 {sum(rule2(P,a,b) for P in E)}, both {k} of {len(E)}, printed {want}');assert k==want
    print('kept by the villas',{v:(rule1(of(v),m,n),rule2(of(v),m,n)) for v in V})
    S=[D[of(v)][0] for v in V];one=lambda P,t:rule1(P,m,n);two=lambda P,t:rule2(P,m,n);both=lambda P,t:one(P,t) and two(P,t);O={}
    # random steps: every place where a rule can be put has the same chance, the rules that end the plan included
    lev={frozenset(frozenset([(r,c)]) for r in range(n) for c in range(m+1)):1.};s=0;Q=defaultdict(float)
    while lev:
        nx=defaultdict(float)
        for P,p in lev.items():
            go=[('j',x) for x in joins(P,m)]+[('c',x) for x,_ in closes(P,m)]
            for a,x in go:
                if a=='j': nx[x]+=p/len(go)
                elif irreducible(x,m,n): Q[min((x,flip(x,n)),key=lambda z:sorted(map(sorted,z)))]+=p/len(go)
        lev=nx;s+=1
    size=lambda P:len(rooms(P,m,n))
    def part(g,pick,w): A=[P for P in D if pick(P)];return sum(w(P) for P in A if g(P,None))/sum(w(P) for P in A)
    for name,g in (('rule 1',one),('rule 2',two),('both',both),('front as back',lambda P,t:twin(P))):
        ways=lambda P:D[P][1];r={'share':{s:share(g,s) for s in (3,4)}}
        for how,ps in (('count',[share(g,s) for s in S]),('equal',[share(g,s,True) for s in S]),('steps',[part(g,lambda P,s=s:D[P][0]==s,lambda P:Q[P]) for s in S]),('rooms',[part(g,lambda P,v=v:size(P)==size(of(v)),ways) for v in V])):
            k=sum(bool(g(of(v),None)) for v in V);r[how]=dict(expected=sum(ps),found=k,so_many_or_more=tail(ps,k)[0])
        O[name]=r;print(name,{k:round(x,3) for k,x in r['share'].items()},*(f"| {h}: expected {r[h]['expected']:.2f}, found {r[h]['found']}, one time in {1/r[h]['so_many_or_more']:.0f}" for h in ('count','equal','steps','rooms')))
    for name,g in (('rule 2',two),('both',both)):
        ps=[]
        for s in S: A=[(P,w) for P,w,_ in L[s] if g(P,None)];ps.append(sum(w for P,w in A if twin(P))/sum(w for _,w in A))
        O['front as back, given '+name]=dict(expected=sum(ps),so_many_or_more=tail(ps,3)[0]);print('front as back among plans that keep',name,': expected %.2f, three or more %.3f'%(sum(ps),tail(ps,3)[0]))
    json.dump(O,open('palladio/provisos.json','w'),indent=1)
