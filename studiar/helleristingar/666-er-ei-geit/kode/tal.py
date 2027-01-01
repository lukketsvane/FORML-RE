"""Every number printed in "666 is a goat", worked out again from the tables in ../resultat, page by page.

   python tal.py        needs only numpy and pandas

A line that does not agree with the booklet is marked NO, and the program then ends with an error."""
import re,sys,os,math,collections
import numpy as np,pandas as pd
from functools import lru_cache
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','resultat','');wrong=[]
def say(page,what,got,printed):
    ok=got==printed;print(f"{'ok ' if ok else 'NO '} p. {page:<3} {what}: {got}"+('' if ok else f'   (printed: {printed})'))
    if not ok: wrong.append(what)
def pct(a,b,d=0): x=round(float(100*a/b)+1e-9,d);return x if d else int(x)

# ---------- the rule: 1 is a dot, to multiply is to join at one point, the n-th prime is the drawing n hung on a line ----------
s=np.ones(3_000_000,bool);s[:2]=False
for i in range(2,1733):
    if s[i]: s[i*i::i]=False
PRIME=[None]+np.flatnonzero(s).tolist();PLACE={p:k for k,p in enumerate(PRIME)}
def factors(n):
    f=[];d=2
    while d*d<=n:
        while n%d==0: f.append(d);n//=d
        d+=1
    return f+[n]*(n>1)
@lru_cache(None)
def tree(n): return tuple(sorted(tree(PLACE[p]) for p in factors(n)))
def number(t):
    r=1
    for c in t:
        k=number(c)
        if k is None or k>=len(PRIME): return None
        r*=PRIME[k]
    return r
def graph(t):
    A=[[]]
    def go(t,u):
        for c in t: v=len(A);A.append([u]);A[u].append(v);go(c,v)
    go(t,0);return A
def held(A,u,p=-1): return tuple(sorted(held(A,v,u) for v in A[u] if v!=p))
def lowest(A): return min((k for k in (number(held(A,u)) for u in range(len(A))) if k),default=None)
@lru_cache(None)
def name(n): return lowest(graph(tree(n)))          # one drawing has a number from each point; its name is the lowest
def without(A,u): return [[v-(v>u) for v in a if v!=u] for i,a in enumerate(A) if i!=u]
def with_line(A,u): return [a+[len(A)] if i==u else a for i,a in enumerate(A)]+[[u]]
def lines(A):
    """bends on every line that ends free, bends on every line between two joints, and bends of a line on its own"""
    if max(map(len,A))<3: return [],[],[len(A)-2] if len(A)>1 else []
    free,inner=[],[]
    for u in range(len(A)):
        for v in A[u] if len(A[u])>2 else []:
            b=0;p,q=u,v
            while len(A[q])==2: b+=1;p,q=q,[w for w in A[q] if w!=p][0]
            if len(A[q])==1: free.append(b)
            elif u<q: inner.append(b)
    return free,inner,[]
def brackets(k):
    """'(()(()))' -> the drawing"""
    A=[];st=[]
    for c in k:
        if c==')': st.pop();continue
        A.append(st[-1:])
        if st: A[st[-1]].append(len(A)-1)
        st.append(len(A)-1)
    return A
def spoken(s):
    """an answer such as 'A.0 A.1 AB0 B.0 B.0' -> the drawing: A.1 is a line from the joint A to a tip that bends once, AB0 a straight line from A to B, ..3 a line on its own that bends three times"""
    if not re.fullmatch(r'((\.\.\d+|[A-Z]\.\d+|[A-Z][A-Z]\d+)( |$))+',str(s)): return None
    G=collections.defaultdict(list);k=0
    for t in s.split():
        p=t[0]
        for j in range(int(t[2:])+1):
            k+=1;q=t[1] if j==int(t[2:]) and t[1]!='.' else k;G[p].append(q);G[q].append(p);p=q
    I={v:i for i,v in enumerate(G)};A=[[I[w] for w in G[v]] for v in G];seen={0};st=[0]
    while st:
        for w in A[st.pop()]:
            if w not in seen: seen.add(w);st.append(w)
    return A if len(seen)==len(A) and sum(map(len,A))==2*(len(A)-1) else None

print('the rule')
assert len({tree(n) for n in range(1,20001)})==20000 and all(number(tree(n))==n for n in range(1,20001));print('ok        1 to 20,000 to drawings and back again, no two alike')
say(2,'the primes in order',PRIME[1:13],[2,3,5,7,11,13,17,19,23,29,31,37]);say(2,'7 x 2 x 2 x 2',7*2*2*2,56)
say(3,'3 is also 4, 5 is also 6, 7 is also 8',[name(4),name(6),name(8)],[3,5,7])
say(4,'666, and the back of the goat',(factors(666),PRIME[12]),([2,3,3,37],37))
say(5,'lines at every step from the dot to the goat',[len(graph(tree(n)))-1 for n in (1,2,3,6,12,37,74,148,222,444,666)],list(range(11)))
def ways_to(A,seen):
    """in how many ways can A be drawn from a dot, one line at a time?"""
    n=lowest(A)
    if n not in seen: seen[n]=1 if len(A)<2 else sum(ways_to(B,seen) for B in {lowest(B):B for B in (without(A,u) for u in range(len(A)) if len(A[u])==1)}.values())
    return seen[n]
between={}
say(7,'ways to draw the goat, and drawings from the dot to the goat',(ways_to(graph(tree(666)),between),len(between)),(550,38));say(7,'6 is now 5 and 37 is 24',(name(6),name(37)),(5,24))
say(9,'the largest number that goes into 12 and 78, the smallest that both go into',(int(np.gcd(12,78)),int(np.lcm(12,78))),(6,156))
level=[{1:[[]]}]
for n in range(8): level.append({lowest(B):B for A in level[-1].values() for B in (with_line(A,u) for u in range(len(A)))})
ROOMS={m:A for l in level for m,A in l.items()};say(10,'ways to join up to eight lines; up to six',(len(ROOMS),sum(map(len,level[:7]))),(95,25))
EMPTY=[80,96,99,160,170,192,289,323];say(10,'empty rooms that need a line with two bends; the others',(sum(max(sum(lines(ROOMS[m]),[]))>1 for m in EMPTY),[sorted(lines(ROOMS[m])[0]) for m in EMPTY if max(sum(lines(ROOMS[m]),[]))<2]),(6,[[0]*5+[1],[0]*6+[1]]))
LETTERS={'I':'..0','CGJLUV':'..1','NSZ':'..2','MW':'..3','TY':'A.0 A.0 A.0','KX':'A.0 A.0 A.0 A.0','F':'A.0 A.0 A.1','E':'A.0 A.1 A.1','H':'A.0 A.0 AB0 B.0 B.0'}
CAPS=sorted(lowest(spoken(v)) for v in LETTERS.values());say(19,'capitals that never close a ring, and their numbers',(sum(map(len,LETTERS)),CAPS),(19,[2,3,5,7,9,12,16,18,28]))

def strokes(k):
    """a line with k strokes on it: a ship, or a sun with k rays that is cut open between two of them"""
    A=[[] for _ in range(2*k+2)]
    for a,b in [(j,j+1) for j in range(k-1)]+[(j,k+j) for j in range(k)]+[(0,2*k),(k-1,2*k+1)]: A[a].append(b);A[b].append(a)
    return A
say(22,'a sun with seven rays, cut open between two of them',lowest(strokes(7)),392498)

print('\nthe rocks')
L=pd.read_csv(R+'figurar.csv.gz',keep_default_na=False,dtype={'nummer':str});L['nummer']=[int(x) if x else None for x in L.nummer];S=L[L.av28==28];DRAW={k:brackets(k) for k in set(L.teikning)}
lands=lambda d:len({c for x in d.land for c in x.split('/')});assert all(lowest(DRAW[k])==n for k,n in L[['teikning','nummer']].drop_duplicates().dropna().sample(400,random_state=1).itertuples(index=False));print('ok        400 drawings by lot have the number that stands in the table')
for what,d,w in (('large',L,(26293,37,2102)),('small',S,(7932,32,438))): say(23,what+' set: figures, countries, drawings',(len(d),lands(d),d.teikning.nunique()),w)
c=L.teikning.value_counts();T12=c.index[:12];num=dict(zip(L.teikning,L.nummer));COMMON=[int(num[k]) for k in T12]
say(16,'made only once, and the others',(int((c==1).sum()),len(c)-12),(1354,2090));say(16,'the twelve commonest',COMMON,[3,28,7,12,56,42,98,182,2,16,18,266])
say(16,'figures of each',[int(c[k]) for k in T12],[1743,1547,1483,1282,1223,1190,1171,983,853,696,603,410]);say(16,'countries of each',[lands(L[L.teikning==k]) for k in T12],[28,21,22,23,20,24,19,21,19,19,22,17])
say(23,'made by the twelve commonest, large and small set, per cent',[pct(d.teikning.value_counts()[:12].sum(),len(d)) for d in (L,S)],[50,67]);say(23,'drawn like a capital letter, per cent',[pct(d.nummer.isin(CAPS).sum(),len(d)) for d in (L,S)],[33,48])
for page,n,w in ((8,666,(30,10)),(17,182,(983,21))): d=L[L.nummer==name(n)];say(page,f'figures and countries with {n}',(len(d),lands(d)),w)

print('\nlimbs')
def limbs(d):
    n=collections.Counter()
    for k,v in d.teikning.value_counts().items():
        for b in lines(DRAW[k])[0]: n[b>1]+=int(v)
    return n[True],n[True]+n[False]
a,b=limbs(L);say(23,'limbs that bend twice or more, large and small set, per cent',[pct(*limbs(d),1) for d in (L,S)],[1.1,.7]);say(13,'that is one in',int(round(b/a,-1)),90)
E=pd.read_csv(R+'lengder.csv.gz');E['two']=E.knekkar>1;E['small']=E.id.isin(set(S.id));far=E[E.lengd>=4]
say(13,'long limbs, large and small set, per cent; one in',([pct(d.two.sum(),len(d),1) for d in (far[far.slag=='lem'],far[far.small&(far.slag=='lem')])],int(round(1/far[far.slag=='lem'].two.mean(),-1))),([2.4,1.5],40))
say(13,'long lines on their own, per cent',[pct(d.two.sum(),len(d)) for d in (far[far.slag=='strek'],far[far.small&(far.slag=='strek')])],[26,21])
t=far.assign(b=pd.cut(far.lengd,[4,6,8,11,15,20,30],right=False)).pivot_table(index='b',columns='slag',values='two',observed=True);print('          per cent, limb and line on its own, at the same length in widths:',', '.join(f'{i.left}-{i.right}: {100*a:.1f} and {100*b:.1f}' for i,a,b in zip(t.index,t.lem,t.strek)));say(13,'less than half as common in a limb at every length up to 30 widths',bool((t.lem<.5*t.strek).all()),True)
by={g:limbs(L[L.land.str.split('/').map(lambda x:g in x)]) for g in {c for x in set(L.land) for c in x.split('/')}};top=sorted(by,key=lambda g:-by[g][1])[:13];r={g:pct(*by[g],1) for g in top};print('          per cent in the thirteen countries with the most limbs:',r)
say(13,'countries with about two in a hundred or fewer, and the last one',(sum(v<2.2 for v in r.values()),pct(*by['FR'])),(12,5));bego=L[L.id.str.contains('bego')];print('          of the',by['FR'][0],'in France',limbs(bego)[0],'are at Mont Bego')

print('\nthe goats of the upper Indus')
G=pd.read_csv(R+'geiter.csv',keep_default_na=False);assert (G.horn!='').eq(G.knekkar>2).all()
for what,m,w in (('the upper Indus',G.land=='PK',(2204,105)),('other places, by lot',G.land!='PK',(1500,4))): say(14,'goats of '+what+', and those with a horn that bends three times or more',(int(m.sum()),int((m&(G.horn=='ja')).sum())),w)
g=G[G.id=='manp11-t068-06'].iloc[0];say(14,'bends in the two horns of the first goat',(int(g.nest),int(g.knekkar)),(10,11))
UP=[2,3,5,11,31,127,709,5381,52711,648391,9737333,174440041,3657500101,88362852307,2428095424619,75063692618249,2586559730396077,98552043847093519,4123221751654370051,188272405179937051081,9332039515881088707361,499720579610303128776791,28785866289100396890228041]
s=np.ones(100_000_000,bool);s[0]=False                                     # the odd numbers below 200 million
for i in range(3,14143,2):
    if s[i//2]: s[i*i//2::i]=False
at=lambda x:int(s[:x//2+1].sum())+1 if x>2 and s[x//2] else int(x==2);say(15,'every number up the horn is the prime whose place is the number before it, up to 11 bends',[at(b) for b in UP[1:12]],UP[:11])
ZETA=[None,None]+[sum(k**-z for k in range(1,1000))+1000**(1-z)/(z-1)+1000**-z/2+z*1000**(-z-1)/12 for z in map(float,range(2,400))]
def riemann(x):
    """Riemann's estimate of how many primes there are up to x"""
    t=r=1.;l=math.log(x)
    for k in range(1,398): t*=l/k;r+=t/(k*ZETA[k+1])
    return r
say(15,"the others too, by Riemann's estimate to one part in a hundred thousand",all(abs(riemann(b)/a-1)<1e-5 for a,b in zip(UP[11:],UP[12:])),True)
x=float(UP[-1])
for _ in range(60): x*=1+(UP[-1]/riemann(x)-1)*math.log(x)/(math.log(x)-1)
say(15,'the first ten digits of the prime for 23 bends, and how many digits it has',(f'{int(x):,}'[:13],len(str(int(x)))),('1,776,891,233',28))

print('\nthree counts')
Q=pd.read_csv(R+'lesingar.csv',keep_default_na=False)
def count(s): A=spoken(s);return lowest(A) if A else s if s in('ring','loose') else None
Q['c']=[(int(p) if str(p) else None,count(a),count(b)) for p,a,b in zip(Q.program,Q.lesar1,Q.lesar2)];FOUND={1:{'the dot'}};HOW={}
for r in Q[Q.utelaten==0].drop_duplicates('id',keep='last').itertuples():
    m,k=collections.Counter(x for x in r.c if isinstance(x,int)).most_common(1)[0] if any(isinstance(x,int) for x in r.c) else (None,0)
    if k>1: FOUND.setdefault(m,set()).add(r.id);HOW[r.id]=(m,'all three' if k==3 else 'the two readers' if r.c[1]==r.c[2] else 'the program and one reader')
say(10,'rooms with a figure, and the empty ones',(sum(m in FOUND for m in ROOMS),[m for m in sorted(ROOMS) if m not in FOUND]),(87,EMPTY));say(7,'every drawing on the way to the goat has been found',all(m in FOUND for m in between),True)
NAME=[None]+[name(n) for n in range(1,10001)];n=np.arange(10001);four=n>999;five=n%5==0
def found(have): return np.array([False]+[m in have for m in NAME[1:]])
h=found(set(S.nummer)|set(FOUND));say(2,'missing of the first hundred',[int(k) for k in n[1:101] if not h[k]],[80,96,99]);say(12,'found of the first 1,000 and of the first 10,000',(int(h[:1001].sum()),int(h.sum())),(562,1468))
say(12,'one in how many, of four digits ending in 5 or 0, and of the others',tuple(int(round((four&m).sum()/(h&four&m).sum(),k)) for m,k in ((five,-1),(~five,0))),(70,8))
year=[y for y in range(1930,2030) if h[y]];say(21,'years from 1930 to 2029 whose drawing has been found',len(year),30);say(21,'1977 and 1987 are one drawing',name(1977)==name(1987),True)
for what,d,w,k in (('large',L,(7,33),0),('small',S,(.9,10.4),1)): h=found(set(d.nummer)|{1});say(23,what+' set, found of four digits ending in 5 or 0, and of the others, per cent',tuple(pct((h&four&m).sum(),(four&m).sum(),k) for m in (five,~five)),w)
lot=Q[Q.lodd==1];still=lot[lot.av28.astype(int)==28]
def agree(d): v=[(a==b is not None and a is not None,p==a,p==b) for p,a,b in d.c];return [sum(x[k] for x in v) for k in range(3)]+[sum(map(any,v))]
say(23,'figures by lot, and the steadiest of them',(len(lot),len(still)),(60,23));say(23,'agree: the readers, program and first, program and second, two of three',agree(lot),[40,24,25,47]);say(23,'the same for the steadiest',agree(still),[17,16,16,21])
horn=Q[Q.id=='manp11-t068-06'].iloc[0];say(23,'bends in the horns of the first goat, by each of the readers',[sorted(lines(spoken(x))[0])[-2:] for x in (horn.lesar1,horn.lesar2)],[[10,11],[10,11]])
own=[x for r in lot.c for x in r[1:] if isinstance(x,int)];b=[b for s in [*lot.lesar1,*lot.lesar2] if spoken(s) for b in lines(spoken(s))[0]];say(23,"in the readers' own counts: the twelve drawings, and limbs that bend twice, per cent",(pct(sum(x in COMMON for x in own),len(own)),pct(sum(x>1 for x in b),len(b))),(46,1))
A=pd.read_csv(R+'samla.csv',index_col=0).sporingar;say(23,'tracings counted, and taken out by hand',(int(A['talde']),int(A['tekne ut for hand'])),(78636,201));say(23,'close a ring, per cent: nearly half',pct(A['lukkar ein ring'],A['talde']),48)
P=pd.read_csv(R+'trykte.csv');dot=P.nummer==1;say(23,'figures printed with a number, and those that all three counts agree on',(len(P),sum(d or HOW.get(i)==(m,'all three') for i,m,d in zip(P.id,P.nummer,dot))),(122,99));say(23,'printed without two of three',sum(not d and HOW.get(i,(None,))[0]!=m for i,m,d in zip(P.id,P.nummer,dot)),0)
D=pd.read_csv(R+'to-gonger.csv',keep_default_na=False);D=D[(D.teikning_a!='')&(D.teikning_b!='')];size=lambda x:x.str.count(r'\(');say(23,'traced twice and readable both times; the same number, and at most one line apart, per cent',(len(D),pct((D.teikning_a==D.teikning_b).sum(),len(D)),pct(((size(D.teikning_a)-size(D.teikning_b)).abs()<2).sum(),len(D))),(80,49,75))
print('\nevery number agrees with the booklet' if not wrong else f'\n{len(wrong)} do not agree: {wrong}');sys.exit(bool(wrong))
