"""every drawing with up to twelve lines, and every drawing on the way from the dot to 666"""
import sys,pickle;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
import networkx as nx
from matula import *
T={n:['()'] if n<2 else [free({u:list(G.neighbors(u)) for u in G}) for G in nx.nonisomorphic_trees(n)] for n in range(1,14)};pickle.dump(T,open(S+'tal/trees.pkl','wb'))
from lib2 import A_,name_of
def smaller(k):
    A=A_(k);return {free({a:[b for b in A[a] if b!=u] for a in A if a!=u}) for u in A if len(A[u])==1}
way={free(graph(tree(666)))};new=set(way)
while new: new={s for k in new if k!='()' for s in smaller(k)}-way;way|=new
pickle.dump(sorted(way,key=lambda k:(len(k),name_of(k))),open(S+'tal/lattice.pkl','wb'));print({n-1:len(t) for n,t in T.items()},len(way),'on the way to 666')
