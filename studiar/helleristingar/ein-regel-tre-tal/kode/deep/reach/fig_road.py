"""From Tanum to Alta: at each step of the way the place with the most figures. Of seventy drawn by lot at each, scale bars, letters and scraps were struck out by eye and the boats among the rest counted (road_eye.csv);
twenty-four of them are shown, with boats in proportion. Black: boats. python deep/reach/fig_road.py [lots]: 'lots' draws the lots anew, as they were given to the eye"""
from lib import *
import matplotlib.pyplot as plt
HOME=(58.72,11.33);STEP=[0,20,100,200,300,400,500,700,2000];NAME={(58.7,11.3):'Tanum',(58.4,11.5):'Brastad',(58.5,13.4):'Husaby',(58.6,16.1):'Norrköping',(59.6,17.1):'Boglösa',(61.8,5.3):'Vingen',(63.4,16.9):'Nämforsen',(70.0,23.2):'Alta'}
def road():
    e=everything();e=e[e.ok&e.lat.notna()&e.lon.notna()&e.country.isin(['SE','NO','DK','FI'])].copy();e['m']=e.mclass.str.replace(' ?','',regex=False).replace({'hunter_warrior':'anthropomorph','stone_age_boat':'boat','bronze_age_ship':'boat'});e=e[~e.m.isin(['unclassified_motif','scene_composite','cup_mark'])];e['D']=km(*HOME,e.lat.to_numpy(),e.lon.to_numpy());e['p']=list(zip(e.lat.round(1),e.lon.round(1)));e['b']=pd.cut(e.D,STEP,labels=False,include_lowest=True);o=[]
    for b,g in e.groupby('b'):
        n=g.p.value_counts();p=n.index[0];q=g[g.p==p];o.append((p,q,q.D.mean(),(q.m=='boat').mean()));print(STEP[int(b)],STEP[int(b)+1],NAME.get(p,p),len(q),'figures',q.rock.nunique(),'rocks',round(q.D.mean()),'km, boats by name',round((q.m=='boat').mean(),2),'| the whole step',len(g),round((g.m=='boat').mean(),2))
    return o
if __name__=='__main__':
    R=road();E=pd.read_csv('deep/reach/road_eye.csv')
    if 'lots' in sys.argv:
        also_atlas();r=np.random.default_rng(7);P=paths()
        for p,q,D,s in R: q=q[~q.id.isin(AVOID)&q.id.isin(list(P))];q=q.iloc[r.permutation(len(q))[:70]];print(NAME[p],(q.id.to_numpy()==E[E.place==NAME[p]].id.to_numpy()).all())
        sys.exit()
    also_atlas();N=24;TWICE={'Boglösa':[52,65]};W,H=141,177.5;f=page(W,H);ax=canvas(f);h=H/len(R);x0=28.;cols=12;cw=(W-x0)/cols;ch=(h-2.6)/2
    for j,(p,q,D,s) in enumerate(R):
        n=NAME[p];top=H-j*h;g=E[(E.place==n)&(E.eye!='x')];s=(g.eye=='b').mean();print(n,len(g),round(s,3));g=g[~g.j.isin(TWICE.get(n,[]))];b=round(N*s);g=pd.concat([g[g.eye=='b'].head(b),g[g.eye=='o'].head(N-b)]).sort_values('j');assert len(g)==N,(n,len(g))
        if j: ax.plot([0,W],[top]*2,color=HAIR,lw=.5)
        ax.text(0,top-h/2+4.7,n,ha='left',va='center',fontsize=11);ax.text(0,top-h/2-.4,'home' if not j else f'{round(D/10)*10:,} km'.replace(',','\u2009'),ha='left',va='center',fontsize=9.6);ax.text(0,top-h/2-5.2,'%d of 100 boats'%round(100*s) if s else 'no boat',ha='left',va='center',fontsize=9.6)
        for t,(i,e) in enumerate(zip(g.id,g.eye)): z=np.ptp(np.vstack(outline(i)),0);soft(ax,i,x0+cw*(t%cols+.5),top-1.3-ch*(t//cols+.5),min((cw-1.)/z[0],(ch-1.1)/z[1]),color=INK if e=='b' else '#b0b0b0')
    f.savefig('deep/reach/figs/road.pdf');f.savefig('deep/reach/figs/road.png',dpi=130)
