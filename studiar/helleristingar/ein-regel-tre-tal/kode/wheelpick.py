import sys,json;sys.path.insert(0,'work')
from base import *;from draw import *;from axis import axis
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(4,12)&(D['c1.0']==D.cub_t33)];CL=json.load(open('work/clear_fix.json'));miss=[]
new={'10.10':67595,'11.9':42182,'11.16':54901,'12.11':45856,'12.13':49921,'12.14':68190,'12.15':25944,'12.18':44103,'12.19':56432,'12.20':74820}
for k in range(4,13):
    for j,c in enumerate(forms(k,True)):
        key=f'{k}.{j}';q=E[(E.k_t33==k)&(E.cub_t33==c)]
        if len(q) and key not in CL and key not in new: miss.append((k,j,c,q));print('has clear, not picked',key,len(q),(q['c1.5']==q.cub_t33).sum())
CL.update(new)
if miss:
    W,H=8*26,len(miss)*27;fig=page(W,H);ax=canvas(fig)
    for r,(k,j,c,q) in enumerate(miss):
        q=q.copy();q['s']=q.share*3-(q.rough-1)*4-q.holes*.2;q=q.sort_values('s',ascending=False).head(8)
        for m,x in enumerate(q.itertuples()):
            X,Y=13+m*26,H-13-r*27;figure(ax,x.id,X,Y,21,color='#777');axis(ax,x.id,X,Y,21,color='#c00000',lw=.8);ax.text(X,Y-12.4,f'{k}.{j} {x.i} {x.country}',fontsize=5,ha='center')
    fig.savefig('work/miss.png',dpi=105)
json.dump(CL,open('work/clear_fix2.json','w'));print(len(CL))
