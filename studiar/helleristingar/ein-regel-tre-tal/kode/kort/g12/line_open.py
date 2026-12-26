"""Line or body? Were the figures drawn as a line held to a row, and those with a body not? Found on the 7,944 clear figures when all was open. The figures with a joint in doubt had not been sorted by breadth before the tenth round was published.
Needs work/line_body_{0..3}.pkl (line_body.py). usage: line_open.py clear | doubt"""
import sys;what=sys.argv[1];sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
M=pd.concat([pd.read_pickle(f'work/line_body_{a}.pkl') for a in range(4)]);M['B']=M.body/M.limb
A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].merge(M[['i','B']],on='i');A['by']=A.source.astype(str)+'|'+A.site.astype(str);A['m']=A.mclass.str.replace(' ?','',regex=False);A['k']=A.k_t33.astype(int);clear=A['c1.0']==A.cub_t33
A=A[clear if what=='clear' else ~clear].reset_index(drop=True);STEPS=[0,1.3,2,3,4.5,6,1e9];NAME=['1.3 or less','1.3 to 2','2 to 3','3 to 4.5','4.5 to 6','over 6']
def show(q,B=600):
    if len(q)<20: return f'{len(q):6d}  too few',0,1
    q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=B);return f"{len(q):6d}  held {100*f['held']:3.0f} of 100 ({lim(b.held)})   a fork weighs {f['one']:.2f} ({lim(b.one)})",f['held'],f['one']
third=lambda q,n=3:np.minimum((q.groupby('k').B.rank(pct=True)*n-1e-9).astype(int),n-1)
def split(name,q): t=third(q);return name,[show(q[t==j]) for j in range(3)]
if __name__=='__main__':
    print(what,len(A),'figures from',A.by.nunique(),'places');J=[A[(A.B>a)&(A.B<=b)] for a,b in zip(STEPS,STEPS[1:])]+[A[A.B<=2],A[A.B>4.5]]
    A['cell']=A.source.astype(str)+'~'+A.m;A['n_']=A.groupby(['cell','k']).id.transform('size');S=A[A.n_>=4];rk=S.groupby(['cell','k']).B.rank(pct=True);J+=[S[rk<=.5],S[rk>.5]]
    R=Parallel(4)(delayed(show)(q) for q in J)
    for n,r in zip([f'body {x} times as broad as the limbs' for x in NAME]+['LINES, up to twice','BODIES, over 4.5 times','same kind, book and number of limbs: slimmer half','                                      broader half'],R): print(f'{n:52s}',r[0])
    print(f'\n1  lines held more than bodies by {100*(R[6][1]-R[7][1]):.0f} of 100 (at least 30)\n2  over six times: held {100*R[5][1]:.0f} of 100 (at most 10), a fork weighs {R[5][2]:.2f} (.80 to 1.25)\n3  slimmer half held more than the broader by {100*(R[8][1]-R[9][1]):.0f} of 100 (at least 10)\n')
    MAN=['anthropomorph','hunter_warrior'];G=[('ships',A[A.m=='bronze_age_ship']),('goats',A[A.m=='caprid']),('other four-legged animals',A[A.m=='quadruped_other']),('people',A[A.m.isin(MAN)]),('paintings',A[A.technique=='painting']),('carvings',A[A.technique!='painting'])]+[(c,g) for c,g in A.groupby('continent') if len(g)>=150]
    for n,r in Parallel(4)(delayed(split)(n,q) for n,q in G): print(f'{n}: slimmest third held more than the broadest by {100*(r[0][1]-r[2][1]):.0f} of 100');[print('     ',x[0]) for x in r]
