import sys,glob;sys.path.insert(0,'work');sys.path.insert(0,'deep/rings')
from deep import *
from collections import Counter,defaultdict
def load():
    e=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('deep/rings/nest0_*.parquet'))]);d=everything();d=d[d.ok&(d.half2==0)];return d.set_index('id'),e[e.id.isin(set(d.id))]
def tree(g,minr=5.,mina=250,dot=150):
    """pieces of ink nested in fields -> (children) for the tree of pieces; field kept if as wide as 2*minr px and mina px2. Returns root list of pieces: piece=(nfields,[sub pieces per field],node)"""
    R={r[0]:r for r in g};ch=defaultdict(list)
    for r in g:
        if r[1]>=0: ch[r[1]].append(r[0])
    def piece(n):
        F=[f for f in ch[n] if R[f][4]>=minr and R[f][3]>=mina];return (n,[(f,[piece(m) for m in ch[f] if R[m][3]>=dot]) for f in F])
    return [piece(n) for n in ch[0] if R[n][3]>=dot],R
def code(p):
    """'o' a solid piece; (..) a piece with fields, each field [..] listing what is in it"""
    if not p[1]: return 'o'
    return '('+''.join(sorted('['+''.join(sorted(code(q) for q in f[1]))+']' for f in p[1]))+')'
def mine(d):
    """like ok, but figures in several pieces stay in: ok asks for .8 of the ink in one piece, and rings in rings are pieces in pieces"""
    return ~d.dup&~d.twice.fillna(False).astype(bool)&~d.media_type.isin(['rubbing_frottage','rti_3d'])&~d.mclass.isin(['non_motif_artifact','fragment_unreadable'])
def load():
    e=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('deep/rings/nest0_*.parquet'))]);d=everything();d=d[mine(d)&(d.half2==0)];return d.set_index('id'),e[e.id.isin(set(d.id))]
