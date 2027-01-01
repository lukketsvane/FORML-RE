"""Five good reasons. Five crowds with six limbs, a reason over each, without the line and with it. Grey: rows. Pale: three forks. Black: what stands on the wrong side of the line, which is at six in seven.
And four flocks: goats with seven limbs from four places, the line at two in three."""
import sys;sys.path[:0]=['work','v11']
from coast_real import *
from coast import crowd,S as SHIPS
from base import usable
D=pd.read_parquet('work/D.parquet')
def strips(name,J,share,mark=True,W=141.,TOP=8.,HEAD=6.2,SEP=3.4,word=None):
    H=TOP+sum(h+HEAD for *_,h in J)+SEP*(len(J)-1)+.6;fig=page(W,H);ax=canvas(fig);y=H-TOP;o=[]
    for t,q,asp,h in J:
        a,b=q[q.pairs==2],q[q.pairs>2];ax.text(0,y-1.,t,fontsize=12.5,va='top',style='italic');ax.text(W,y-1.2,f'{len(a)} of {len(q)}' if mark else f'{len(a)} rows of {len(q)}',fontsize=11,va='top',ha='right');n=crowd(ax,a,b,0,W,y-HEAD,h,asp,share=share,mark=mark);o.append((t,len(a),len(q),n));y-=h+HEAD+SEP
    if mark: x=W*share;ax.plot([x,x],[.3,H-TOP+1.],color=INK,lw=1.,zorder=8);ax.text(x,H-.4,word,fontsize=11,ha='center',va='top')
    save(fig,name,120);print(H,o)
if __name__=='__main__':
    six=lambda q:q[q.k==6];J=[('A ship has a hull.',six(SHIPS),2.3,33),('A goat has a back.',six(Q[Q.mclass=='caprid']),1.2,33),('A brush runs on in one line.',six(Q[Q.technique=='painting']),.8,34),('A mammal has a spine.',six(M),1.45,28),('A chair can be anything.',six(C),.75,27)]
    what=sys.argv[1]
    if what=='bare': strips('reasons_bare',J,6/7,mark=False)
    if what=='line': strips('reasons_line',J,6/7,word='six in seven')
    if what=='flocks':
        E=D[usable(D)&~D.dup&(D.mclass=='caprid')&(D.k_t33==7)&(D['c1.0']==D.cub_t33)].copy();E['pairs']=[int(PAIR[7][IX[7][c]]) for c in E.cub_t33];s=E.source.astype(str);strips('flocks4',[('The Altai',E[s.str.contains('altai|kalbak|kyzyl')],1.25,31),('The upper Indus',E[s.str.contains('manp|hodar|thalpan|indus')],1.25,46),('Geghama, Armenia',E[s.str.contains('geghama')],1.25,27),('Syunik, Armenia',E[s=='armenia-syunik'],1.25,44)],2/3,word='two in three')
