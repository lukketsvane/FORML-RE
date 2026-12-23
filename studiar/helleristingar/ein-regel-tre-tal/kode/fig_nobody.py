"""Forty-eight figures with seven to ten limbs, all drawn with one brush. Half were made on rock, and only their middle lines are shown; half were thrown by a computer. Which are which?"""
import sys,json;sys.path.insert(0,'work')
from throw import *
from draw import *
from base import pd,usable
from axis import tree_of
D=pd.read_parquet('work/D.parquet');q=D[usable(D)&~D.dup&D.k_t33.between(7,10)&(D['c1.0']==D.cub_t33)&(D.share>.97)&(D.holes<1)&(D.rough<1.2)&~D.i.isin([59926,1011,99147,99188])].sample(24,random_state=4)
def even_out(E): return [(u,v,even(np.c_[np.convolve(np.pad(p[:,0],6,'edge'),np.ones(13)/13,'valid'),np.convolve(np.pad(p[:,1],6,'edge'),np.ones(13)/13,'valid')] if len(p)>14 else p,24)) for u,v,p,_ in E]
r=np.random.default_rng(8);A=[('rock',x.i,x.id,x.k_t33) for x in q.itertuples()];A+=[('nobody',3000+n,None,a[3]) for n,a in enumerate(A)];o=r.permutation(48);W,PX,PY=141,17.6,19.2;H=6*PY+1;fig=page(W,H);ax=canvas(fig);key=[]
for z,j in enumerate(o):
    t,i,d,k=A[j];x,y=(z%8+.5)*PX+.1,H-(z//8+.5)*PY-1.4
    if t=='rock': E=[(u,v,C*[1,-1]) for u,v,C in even_out(tree_of(d)[0])];key.append(z+1)
    else: a=r.uniform(-.6,.6);M=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);h=np.random.default_rng([71,i]);F=[(h.uniform(-5,5,2),h.uniform(0,6),h.normal(0,.055,2)) for _ in range(5)];bendy=lambda C:C+sum(np.sin(C@f+p)[:,None]*a for f,p,a in F);E=[(u,v,bendy(C)@M.T) for C,u,v in throw(k,i,B=.05).E]
    X=np.vstack([e[2] for e in E]);c=(X.min(0)+X.max(0))/2;w=np.ptp(X,0).max()+.05;P=trace([(0,0,e[2]) for e in E],.052*w,np.random.default_rng(seed(z)),N=420,rough=1.2,frame=(c,w))[0];ax.add_patch(PathPatch(path([p*14.6+[x,y] for p in P]),facecolor=INK,edgecolor='none'));ax.text(x-PX/2+.6,y+PY/2+.6,str(z+1),fontsize=7,va='top',color='#777777')
json.dump(dict(rock=key,ids={int(z+1):int(A[j][1]) for z,j in enumerate(o) if A[j][0]=='rock'}),open('work/nobody.json','w'));print('from rock:',key,q.mclass.value_counts().to_dict());fig.savefig('work/figs/nobody.pdf');fig.savefig('work/figs/nobody.png',dpi=150)
