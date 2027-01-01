"""The same people as in fig_wave, set out by how high their arms are held, with the arms in black."""
import sys;sys.path.insert(0,'work')
from arms_black import *
H=pd.read_pickle('deep/people/people0.pkl').set_index('id',drop=False);I=open('deep/people/wave_ids.txt').read().split();C,R=14,20;W,HH=141,178;cw,ch=W/C,HH/R;fig=page(W,HH);ax=canvas(fig);bad=[]
for j,i in enumerate(I):
    r=H.loc[i];c,k=divmod(j,R);X=np.vstack(outline(i));w,h=np.ptp(X,0);s=min(cw*.93/w,ch*.93/h)*max(w,h)
    try: man(ax,r,(c+.5)*cw,HH-(k+.5)*ch,s,light='#b4b4b4')
    except Exception as e: bad.append((i,repr(e)[:60]))
print(len(I),'left out',bad);fig.savefig('deep/people/figs/wave_black.pdf');fig.savefig('deep/people/figs/wave_black.png',dpi=170)
