"""What a likeness of form is made of. For two of a kind with as many limbs: how often the count gives them one form, how often strangers more than 1,000 km apart have one, and how often two on one sheet have one.
python deep/reach/layers.py: all figures as read, and then the clear ones alone. Not predicted: read off both halves after they had been opened"""
from test import *
def layers(q,lo=6,hi=12,B=400,far=5):
    q=q[q.k.between(lo,hi)].reset_index(drop=True);C=[];L=[]
    for k,g in q.groupby('k'):
        if len(g)<10: continue
        p=Pairs(g.reset_index(drop=True).assign(all='x'),pd.get_dummies(g.form).to_numpy(float),['all'],raw=True);D=p.D.sum(0)
        if np.ndim(D) and len(D)>far and D[0]>0 and D[far]>0: C.append((p,D[0]));L.append((law(int(k),cubic=True)**2).sum())
    w=np.array([c[1] for c in C]);c=(w*L).sum()/w.sum();f=lambda V:np.array([(w*np.nan_to_num(V[:,j])).sum()/(w*np.isfinite(V[:,j])).sum() for j in range(6)]);e=f(np.array([p.at() for p,_ in C]));cell=[]
    b=np.array([f(np.array([p.at(np.random.default_rng(1000*j+i).poisson(1,p.K).astype(float)) for i,(p,_) in enumerate(C)])) for j in range(B)]);z=lambda x:np.nanpercentile(x,[2.5,97.5])
    return dict(n=len(q),count=c,sheet=e[0],next=e[1],far=e[5],sheet_l=z(b[:,0]),next_l=z(b[:,1]),far_l=z(b[:,5]),carried_l=z(b[:,0]-b[:,5]))
def line(n,q,lo,hi):
    r=layers(q,lo,hi);p=lambda a:f"{100*r[a]:.1f} ({100*r[a+'_l'][0]:.0f} to {100*r[a+'_l'][1]:.0f})";print(f"{n:18s}{lo}-{hi:<3d}{r['n']:6d}  by itself {100*r['count']:.1f} | strangers {p('far')} | next sheet {p('next')} | one sheet {p('sheet')} | carried {100*(r['sheet']-r['far']):.1f} ({100*r['carried_l'][0]:.0f} to {100*r['carried_l'][1]:.0f})",flush=True);return r
if __name__=='__main__':
    d=pd.read_pickle('deep/reach/d.pkl');sy=d.site.astype(str).str.contains('Syunik')|d.source.astype(str).str.contains('syunik',case=False)
    for t,q in (('all, as read',d),('clear only',d[d.clear]),('first half',d[d.half2==0]),('second half',d[d.half2==1]),('without Syunik',d[~sy]),('clear, without Syunik',d[d.clear&~sy])):
        print(t,len(q))
        for n,v in KINDS.items():
            for lo,hi in (((6,12),(6,8),(8,12)) if t[:3] in ('all','cle') and 'Sy' not in t else ((6,12),)):
                try: line(n,q[q.mclass.isin(v)],lo,hi)
                except Exception as e: print(n,lo,hi,'too few',type(e).__name__)
