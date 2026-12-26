"""All 82 forms with four to twelve limbs, each as one clear figure where there is one. Numbers, clear figures only: grey, how many the count expects; black, how many there are."""
import sys,json;sys.path.insert(0,'work')
from pick import *;from collections import Counter
FIX=json.load(open('work/plate_fix.json')) if os.path.exists('work/plate_fix.json') else {}
def choose():
    U=table();U['score']+=((U['c1.0']==U.cub_t33)*1.+(U['c1.5']==U.cub_t33))*.8;D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup];used=Counter();sites=set();out=[];WH=json.load(open('work/clear_fix2.json'));CE=E[E['c1.0']==E.cub_t33]
    for k in range(4,13):
        for j,c in enumerate(forms(k,True)):
            key=f'{k}.{j}'
            z=CE[(CE.k_t33==k)&(CE.cub_t33==c)]
            if key in FIX and (len(z)==0 or FIX[key] in set(z.i)): x=D[D.i==FIX[key]].iloc[0];assert x.k_t33==k and x.cub_t33==c,key
            else:
                q=U[(U.k_t33==k)&(U.cub_t33==c)]
                if len(z): q=q[q.i.isin(z.i)];q=q[q.i!=WH.get(key)] if len(z)>1 else q
                if len(q)==0: q=(z if len(z) else E[(E.k_t33==k)&(E.cub_t33==c)]).copy();q=q[q.i!=WH.get(key)] if len(q)>1 else q;q['score']=q.share*3-(q.rough-1)*5-q.holes*.3
                if len(q)==0: out.append((k,j,c,None));continue
                q=q.sort_values('score',ascending=False).head(25);s=q.score-[.55*used[a]/6+.75*used[b]/6+(9 if t in sites else 0) for a,b,t in zip(q.family,q.continent,q.site)];x=q.loc[s.idxmax()]
            used[x.family]+=1;used[x.continent]+=1;sites.add(x.site);out.append((k,j,c,x))
    return out,E
if __name__=='__main__':
    O,E=choose();CE=E[E['c1.0']==E.cub_t33];ax1={(k,j) for k in range(4,13) for j,f in enumerate(feats(k,True)) if f[2]==min(feats(k,True)[:,2])};O.sort(key=lambda o:(o[0],(o[0],o[1]) not in ax1,o[1]));N=10;R=9;W,H=141,184;cw,ch=W/N,H/R;s=12.2;fig=page(W,H);ax=canvas(fig);kk=0
    for q,(k,j,c,x) in enumerate(O):
        X=(q%N+.5)*cw;Y=H-(q//N)*ch;icon(ax,c,X+cw/2-3.4,Y-2.9,4.6,.45,color=MID)
        if k!=kk: ax.text(X-cw/2+.4,Y-.6,str(k),fontsize=10,va='top',weight='semibold');kk=k
        clear=x is not None and x['c1.0']==c
        if x is not None: figure(ax,x.id,X,Y-ch/2-1.4,s,color=INK if clear else '#9a9a9a')
        else: icon(ax,c,X,Y-ch/2-1.4,s*.82,.5,color=PALE)
        n=int(((CE.k_t33==k)&(CE.cub_t33==c)).sum());e=(CE.k_t33==k).sum()*LAW[k][j];f=lambda v:(f'{v:,.0f}'.replace(',','\u2009') if v>=1 else f'{v:.1f}'.lstrip('0') if v>=.095 else f'{v:.2f}'.lstrip('0'))
        ax.text(X-.6,Y-ch+1.2,f(e),ha='right',va='center',fontsize=6.6,color=MID);ax.text(X+.6,Y-ch+1.2,f(n) if n else '0',ha='left',va='center',fontsize=6.6)
        if '--id' in sys.argv and x is not None: ax.text(X-cw/2+.3,Y-5.2,f'{k}.{j} {x.i}',fontsize=4.2,color='#c00000')
    fig.savefig('work/figs/plate.pdf');fig.savefig('work/figs/plate.png',dpi=190);json.dump({f'{k}.{j}':None if x is None else int(x.i) for k,j,c,x in O},open('work/plate_pick.json','w'))
    print(Counter(x.family for *_,x in O if x is not None),Counter(x.continent for *_,x in O if x is not None))
