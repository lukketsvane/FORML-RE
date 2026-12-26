"""Kind by kind, for the names that stand: the slimmest third and the broadest. Sixty of each by lot, with as many rows among them as in the whole third. The line stands where the count would have it for figures with as many limbs. The held shares are from stroke_names.py."""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from stroke_plate import *
AV={59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956};N=60;MAN=['anthropomorph','hunter_warrior'];FIVE=MAN+['bronze_age_ship','caprid','quadruped_other']
KIND=[('Ships',lambda m:m=='bronze_age_ship',2.25,(95,66)),('Goats',lambda m:m=='caprid',1.2,(83,16)),('Other four-legged animals',lambda m:m=='quadruped_other',1.35,(78,0)),('Everything else',lambda m:~m.str.replace(' ?','',regex=False).isin(FIVE),1.1,(66,10)),('People',lambda m:m.isin(MAN),.62,(4,0))]
def thirds(q): t=np.minimum((q.groupby('k').B.rank(pct=True)*3-1e-9).astype(int),2);return q[t==0],q[t==2]
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet',columns=['i','id']).rename(columns={'i':'num'});E=measured(Q).merge(D,on='id');W=71.;GUT=8.;H1=31.6;LBL=5.8;TOP=9.;GAP=2.2;H=TOP+5*(LBL+H1)+4*GAP+.6;fig=page(2*W+GUT,H);ax=canvas(fig)
    for x,t in ((0,'Strokes'),(W+GUT,'Bodies')): ax.text(x,H-1.,t,fontsize=15,ha='left',va='top')
    y=H-TOP
    for name,pick,aspect,held in KIND:
        q=E[pick(E.mclass)]
        for j,(z,x) in enumerate(zip(thirds(q),(0,W+GUT))):
            line=float(np.mean([ROW[k] for k in z.k]));share=float((z.pairs==2).mean());ok=z[~z.id.isin(OUT)&~z.num.isin(AV)];r=round(N*share);g=ok[ok.pairs==2].sample(r,random_state=4);b=ok[ok.pairs>2].sample(N-r,random_state=4);c=crowd(ax,g,b,x,W,y-LBL,H1,aspect,fill=.9,share=line)
            ax.plot([x+line*W]*2,[y-LBL+.3,y-LBL-H1-.3],color=INK,lw=1.1,zorder=8,solid_capstyle='butt');ax.text(x,y-1.,name,fontsize=10,ha='left',va='top');ax.text(x+W,y-1.,f'{held[j]} of 100 held',fontsize=10,ha='right',va='top',style='italic');print(f"{name} {'broadest' if j else 'slimmest'} {len(z)}: rows {100*share:.1f}, line {100*line:.1f}, black {c}, body {z.B.quantile(.1):.1f} to {z.B.quantile(.9):.1f}, median {z.B.median():.1f}")
        y-=LBL+H1+GAP
    fig.savefig('v11/figs/stroke_kinds_full.pdf');fig.savefig('v11/figs/stroke_kinds.png',dpi=130);subprocess.run([sys.executable,'g12/thin.py','v11/figs/stroke_kinds_full.pdf','v11/figs/stroke_kinds.pdf'],check=True);print(os.path.getsize('v11/figs/stroke_kinds.pdf')//1000,'kB',round(H,1),'mm')
