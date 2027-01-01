"""The edge of the rock. One figure, and two others of its kind out of the same book and the same place: one from its own rock, one from another rock. How often is the one from its own rock the more alike? The draughtsman is the same for all three."""
import sys;sys.path[:0]=['work','deep/places']
from hand import looks,ns,km
from joined import place
from deep import *
KIND={'bronze_age_ship':'ships','anthropomorph':'people','caprid':'goats','quadruped_other':'other four-legged'}
PEN=['limbs','height','line','up','down','mean']   # what a thicker pen does not change
def figs(h,only=None):
    d=everything();d['place'],_=place(d);d=d[d.ok&(d.half2==h)&d.k.between(3,30)&(d['len']>0)&(d.maxr>0)&d.place.notna()&d.mclass.isin(KIND)].reset_index(drop=True)
    d['book']=d.source.str.replace(r'^brandberg-(naib|amis|hun|sou|uma|umu).*','pager',regex=True);d['cell']=d.book+' | '+d.place+' | '+d.mclass;L=[]
    for m,q in d.groupby('mclass'): Z=looks(q.reset_index(drop=True));Z.index=q.index;L.append(Z)
    return d,pd.concat(L).sort_index()
def edges(d,Z,cols=None,cap=300,seed=0,lone=False):
    """for every figure with a companion on its rock and at least 10 strangers in its cell: the share of strangers that are less alike than the companion, averaged over companions. One line a figure."""
    X=Z[cols] if cols else Z;o=[]
    for c,q in d.groupby('cell'):
        q=q.sample(min(len(q),cap),random_state=seed);
        if q.rock.nunique()<4 or len(q)<15: continue
        x=X.loc[q.index].to_numpy();E=np.sqrt(((x[:,None]-x[None])**2).sum(-1));R=pd.factorize(q.rock)[0];S=R[:,None]==R
        for i in range(len(q)):
            a=S[i].copy();a[i]=False;f=E[i][~S[i]]
            if a.any() and len(f)>=10: f=np.sort(f);s=1-(np.searchsorted(f,E[i][a])+np.searchsorted(f,E[i][a],'right'))/2/len(f);o.append((c,q.rock.iloc[i],s.mean()))
    return pd.DataFrame(o,columns=['cell','rock','s'])
def sums(t,rng,B=400,cap=6):
    a=t.groupby(['cell','rock']).s.agg(['mean','size']).reset_index();w=np.minimum(a['size'],cap).to_numpy(float);m=a['mean'].to_numpy();j=rng.integers(len(a),size=(B,len(a)));b=(m[j]*w[j]).sum(1)/w[j].sum(1);return 100*(m*w).sum()/w.sum(),*(100*np.percentile(b,[2.5,97.5])),len(t),len(a)
if __name__=='__main__':
    d,Z=figs(0);rng=np.random.default_rng(3)
    for n,cols in (('all looks',None),('no pen',PEN),('limbs only',['limbs']),('height only',['height']),('not limbs',[c for c in Z if c!='limbs'])):
        t=edges(d,Z,cols);t['kind']=t.cell.str.split(' | ',regex=False).str[2];print(n,'ALL %.1f [%.1f %.1f] n %d rocks %d'%sums(t,rng),' ; '.join('%s %.1f [%.1f %.1f] n %d r %d'%(KIND[k],*sums(q,rng)) for k,q in t.groupby('kind')))
        if n in('all looks','no pen'):
            g=t.groupby('cell');c=pd.DataFrame({'s':100*g.s.mean(),'n':g.size(),'r':g.rock.nunique()});c=c[(c.n>=20)&(c.r>=5)];print('  cells',len(c),'above 50:',(c.s>50).sum(),'median',c.s.median().round(1))
            if n=='no pen': print(c.sort_values('s').round(1).to_string())
    # shuffled rocks: the null
    e=d.copy();e['rock']=e.groupby('cell').rock.transform(lambda s:s.sample(len(s),random_state=5).to_numpy());print('rocks shuffled within the cell %.1f [%.1f %.1f] n %d rocks %d'%sums(edges(e,Z),rng))
