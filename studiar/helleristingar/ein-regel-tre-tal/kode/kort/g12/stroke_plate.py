"""From stroke to body: all our clear figures with eight limbs, in six bands by how many times broader the body is than a limb (line_body.py). By the count nearly every other one would be a row, so the line stands in one place all the way down."""
import sys;sys.path[:0]=['work','v11'];sys.argv=['x']
import coast,cv2,subprocess
from coast import *
from cache import faithful,OUT,MORE
OUT=OUT|MORE
fine=coast.light
def light(f,mm=5.):
    o=[cv2.approxPolyDP((p*8192).astype(np.int32)[:,None],.016/mm*8192,True)[:,0]/8192. for p in fine(f)];o=[p for p in o if len(p)>2];return o if o and faithful(fine(f),o,.15) else fine(f)
coast.light=light;STEPS=[0,1.3,2,3,4.5,6,1e9];SHOW=[1.,1.65,2.5,3.7,5.2,8.]
def measured(q):
    M=pd.concat([pd.read_pickle(f'work/line_body_{a}.pkl') for a in range(4)]);M['B']=M.body/M.limb;M=M.merge(pd.read_parquet('work/D.parquet',columns=['i','id']),on='i');return q.merge(M[['id','B']],on='id')
if __name__=='__main__':
    E=measured(Q);E=E[E.k==8].copy();E['k']=pd.cut(E.B,STEPS,labels=False).astype(int)+1;n=E.groupby('k').size();r=E[E.pairs==2].groupby('k').size();print('figures',n.to_dict(),'rows',r.to_dict(),'of 100',(100*r/n).round(1).to_dict(),'count',round(100*ROW[8],1));print('left out of the drawing:',E[E.id.isin(OUT)|E.i.isin({59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956})].id.tolist())
    LAB=15.;W=150.-LAB;GAP=2.6;TOP=9.;TALL=203.-TOP-GAP*5-.6;BAND={k:TALL*n[k]/n.sum() for k in n.index};H=TOP+sum(BAND.values())+GAP*5+.6;fig=page(W+LAB,H);ax=canvas(fig)
    Y=bands(ax,E[~E.id.isin(OUT)],LAB,H-TOP,W,BAND,GAP,1.15,line={k:ROW[8] for k in BAND},lw=1.1,fill=.92);print('black',Y.pop('black'),'height',round(H,1))
    for k,y in Y.items():                                                    # the mark at the left: a body with six limbs, as many times broader than they are
        b=.42;w=b*SHOW[k-1];x0,x1=1.,10.6;ax.add_patch(plt.Rectangle((x0,y+2-w/2),x1-x0,w,fc=INK,ec='none'))
        for x in (x0+1.3,x0+(x1-x0)/2,x1-1.3):
            for s in (1,-1): ax.add_patch(plt.Rectangle((x-b/2,y+2+w/2 if s>0 else y+2-w/2-2.3),b,2.3,fc=INK,ec='none'))
        ax.text((x0+x1)/2,y+2-w/2-3.1,f'{100*r[k]/n[k]:.0f}',fontsize=11,ha='center',va='top')
    ax.text(LAB,H-1.,'From stroke to body',fontsize=15,ha='left',va='top');fig.savefig('v11/figs/stroke_full.pdf');fig.savefig('v11/figs/stroke.png',dpi=130);subprocess.run([sys.executable,'g12/thin.py','v11/figs/stroke_full.pdf','v11/figs/stroke.pdf'],check=True);print(os.path.getsize('v11/figs/stroke.pdf')//1000,'kB')
