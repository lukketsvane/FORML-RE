"""Sixty clear figures with six to twelve limbs, picked at random, with the axis the program found: does a person count the same limbs?"""
import sys;sys.path.insert(0,'work')
from base import *;from draw import *;from axis import axis
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)];q=E.sample(60,random_state=60);print(len(E),q.k_t33.value_counts().to_dict())
for s in range(3):
    z=q.iloc[20*s:20*s+20];W,H=250,212;fig=page(W,H);ax=canvas(fig)
    for j,x in enumerate(z.itertuples()):
        X=25+50*(j%5);Y=H-28-52*(j//5);figure(ax,x.id,X,Y,42,color='#b9b9b9')
        axis(ax,x.id,X,Y,42,color='#c00000',lw=1.);ax.text(X,Y-25.5,f'{20*s+j+1}: {x.k_t33} limbs  {x.mclass[:16]} {x.i}',fontsize=7,ha='center')
    fig.savefig(f'work/look60_{s}.png',dpi=110)
q[['i','k_t33','mclass','site','country']].to_csv('work/look60.csv')
