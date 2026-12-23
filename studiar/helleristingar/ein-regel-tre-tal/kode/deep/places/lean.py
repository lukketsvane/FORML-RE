"""What neither the pen nor the way the sheet lies can change: the number of limbs, how slender the figure is in the narrowest box that holds it, and how long and how uneven its limbs are. Kept in lean_0.parquet or lean_1.parquet only when asked."""
import sys;sys.path[:0]=['work','deep/places']
from edge import *
from shapely.geometry import MultiPoint
def slim(fid):
    x=np.array(MultiPoint(np.vstack(outline(fid))[::3]).minimum_rotated_rectangle.exterior.coords);a,b=np.hypot(*(x[1]-x[0])),np.hypot(*(x[2]-x[1]));return min(a,b)/max(a,b)
def lean(d):
    L=limbs();L=L[L.id.isin(set(d.id))];g=L.groupby('id').p;s=d.id.map(slim);m=d.id.map(g.mean());u=d.id.map(g.std()).fillna(0)/m;o=[]
    f=pd.DataFrame({'limbs':d.k,'slim':s,'long':m.fillna(m.median()),'uneven':u.fillna(0)},index=d.index)
    return pd.concat([pd.DataFrame({c:ns(q[c]) for c in q},index=q.index) for _,q in f.groupby(d.mclass)]).sort_index()
if __name__=='__main__':
    also_atlas();d,Z=figs(0);F=lean(d);rng=np.random.default_rng(3)
    for n,X in (('all four',F),('limbs',F[['limbs']]),('slim',F[['slim']]),('long',F[['long','uneven']])):
        t=edges(d,X);t['kind']=t.cell.str.split(' | ',regex=False).str[2];print(n,'ALL %.1f [%.1f %.1f] n %d rocks %d'%sums(t,rng),' ; '.join('%s %.1f [%.1f %.1f]'%(KIND[k],*sums(q,rng)[:3]) for k,q in t.groupby('kind')))
        if n=='all four':
            g=t.groupby('cell');c=pd.DataFrame({'s':100*g.s.mean(),'n':g.size(),'r':g.rock.nunique()});c=c[(c.n>=20)&(c.r>=5)];print('  cells',len(c),'above 50:',(c.s>50).sum(),'median',c.s.median().round(1));t.to_csv('deep/places/lean_edges.csv');print(c.sort_values('s').round(1).tail(25).to_string())
    e=d.copy();e['rock']=e.groupby('cell').rock.transform(lambda s:s.sample(len(s),random_state=5).to_numpy());print('shuffled %.1f [%.1f %.1f]'%sums(edges(e,F),rng)[:3])
    from hand2 import auc,dist
    def go(name,q,b):
        x=F.loc[q.index].reset_index(drop=True);q=q.reset_index(drop=True);R=pd.factorize(q.rock)[0];S=R[:,None]==R;D=km(q.lat.fillna(0).to_numpy(),q.lon.fillna(0).to_numpy());np.fill_diagonal(S,False);O=R[:,None]!=R;p=pd.factorize(q.place)[0];sp=p[:,None]==p;G={'one rock':S,'one place, two rocks':O&sp}
        for u,v in zip(b,b[1:]): G[f'other place, {u} to {v} km']=O&~sp&(D>=u)&(D<v)
        print(name,len(q),' | '.join(f'{n} {v[0]:.1f} [{v[1]:.1f} {v[2]:.1f}]' for n,v in auc(dist(x),G,O&~sp,R,rng).items()))
    for m in ('anthropomorph','quadruped_other'): go('Brandberg '+m,d[(d.book=='pager')&(d.mclass==m)],[0,50])
    for m in ('caprid','anthropomorph'): go('Indus '+m,d[(d.source=='manp-indus')&(d.mclass==m)],[0,3,12,30,80])
    for s in ('archive:shfa','archive:atlas'): go(s+' ships',d[(d.source==s)&(d.mclass=='bronze_age_ship')],[0,5,15,50,2000])
