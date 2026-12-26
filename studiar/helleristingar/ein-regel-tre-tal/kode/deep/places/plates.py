"""The atlas: twelve pages, four places to a page. Every place with at least 33 clear figures of six to twelve limbs, when writing, scale bars and frames are struck out (drop.txt); up to MAX of them each, drawn by lot (seed), sorted by limbs, rows (grey) before the others (black).
usage: plates.py [half0|both] : from which rocks the weight of a pair is taken. The pictures always use both halves, the weights only half 0 until the test has been opened."""
import sys,json,os;sys.path[:0]=['work','deep/places']
from deep import *
from joined import place
import weight,matplotlib.pyplot as plt
from ink import ink
from twins import bits,overlap
MAX=60;MODE=(sys.argv+['half0'])[1]
ROUTE=['Alta','Lake Kanozero','The White Sea','Lake Onega','Nämforsen','Vingen','Boglösa','Norrköping','Fredrikstad','Sarpsborg','Skee','Tanum','Kville','Svarteborg','Tossene','Askum','Bro','Foss','Brastad','Minateda','Mont Bego','Foppe di Nadro','Valcamonica, other rocks','Naib, the Brandberg','Circus, the Brandberg','Karoab, the Brandberg','Amis, the Brandberg','Hungorob, the Brandberg',"Ga'aseb, the Brandberg",'Orabes, the Brandberg','Ukhtasar, Syunik','The Geghama Mountains','Shatial','Hodar','Oshibat','Thalpan','Dadam Das','Kalbak-Tash, the Altai','Kyzyl-Kel, the Altai','The upper Yenisei, Tuva','The Minusinsk Basin','Shishkino, the Lena','Nawarla Gabarnmang','Port Hedland','Depuch Island','Murujuga','The Owens Valley','The Hurtado Valley']
def drop():
    f='deep/places/drop.txt';return set(x.split()[0] for x in open(f) if x.strip()) if os.path.exists(f) else set()
def table():
    d=everything();e=d[d.ok].copy();e['place'],e['land']=place(e);e=e[~e.id.isin(drop())];c=e[e.clear&e.k.between(6,12)&e.place.notna()].copy();n=c.groupby('place').size();assert set(n[n>=33].index)==set(ROUTE),set(n[n>=33].index)^set(ROUTE)
    c['pairs']=[weight.pairs(f) for f in c.form];c['row']=c.pairs==2;return e,c   # the columns pairs and row of everything() are empty
def weights(c):
    f=f'deep/places/weights_{MODE}.json'
    if os.path.exists(f): return json.load(open(f))
    R={}
    for p in ROUTE:
        q=c[c.place==p];q=q if MODE=='both' else q[q.half2==0];r=weight.kind(p,q[['k_t33','c1.0','cub_t33','rock']],'rock',B=400)[1];R[p]=r and {x:r[x] for x in ('n','w','lo','hi','off','luck','off_count')}
    json.dump(R,open(f,'w'));return R
def num(x): return 'over 50' if x>50 else 'under .01' if x<.01 else (f'{x:.2f}' if x<9.95 else f'{x:.0f}').lstrip('0')
def said(r):
    if not r: return 'too few to weigh'
    if r['w']<.01: return f"a pair weighs next to nothing, at most {num(r['hi'])}"
    lo='0' if r['lo']<.01 else num(r['lo']);return f"a pair weighs {num(r['w'])}, "+(f"over {lo}" if r['hi']>50 else f"{lo} to {num(r['hi'])}")
def pack(B,W,H,gx=1.5,gy=1.5):
    """order kept; the largest scale at which the boxes B (w,h) fill rows of width W within height H"""
    def rows(u):
        o=[];r=[];x=0
        for i,(a,b) in enumerate(B*u):
            if r and x+a>W: o.append(r);r=[];x=0
            r.append(i);x+=a+gx
        o.append(r);return o
    def tall(u): return sum(max(B[i,1] for i in r)*u for r in rows(u))+gy*(len(rows(u))-1)
    lo,hi=1.,40.
    for _ in range(40):
        m=(lo+hi)/2
        if tall(m)<=H and (B[:,0]*m).max()<=W: lo=m
        else: hi=m
    return lo,rows(lo)
def even(w,n,gx=1.5):
    """break the widths w into n lines, order kept, so that the widest line is as narrow as can be"""
    lo,hi=max(w),sum(w)+gx*len(w)
    def cut(m):
        o=[[]];x=0
        for i,a in enumerate(w):
            if o[-1] and x+a>m: o.append([]);x=0
            o[-1].append(i);x+=a+gx
        return o
    for _ in range(40):
        m=(lo+hi)/2
        if len(cut(m))<=n: hi=m
        else: lo=m
    return cut(hi)
def band(ax,ids,row,x0,y1,W,H):
    O=[outline(i) for i in ids];S=np.array([np.ptp(np.vstack(o),0) for o in O]);a=np.clip((S[:,0]*S[:,1])**-.33,1,2.1);u,R=pack(S*a[:,None],W,H);R=even(list(S[:,0]*a*u),len(R));tall=[max(S[i,1]*a[i] for i in r)*u for r in R];gy=min((H-sum(tall))/max(len(R)-1,1),4);y=y1
    if gy<.6: u*=.96;tall=[t*.96 for t in tall];gy=(H-sum(tall))/max(len(R)-1,1)
    for r,h in zip(R,tall):
        w=[S[i,0]*a[i]*u for i in r];g=(W-sum(w))/max(len(r)-1,1);x=x0
        for i,wi in zip(r,w): ink(ax,ids[i],x+wi/2,y-h/2,a[i]*u,color='#a3a3a3' if row[i] else INK);x+=wi+g
        y-=h+gy
    return u
def once(ids):
    """of two tracings of one figure keep the first"""
    V=overlap(np.array([bits(i) for i in ids]))>.72;k=[]
    for i in range(len(ids)): k.append(not any(V[i,j] and k[j] for j in range(i)))
    return np.array(k)
if __name__=='__main__':
    also_atlas();e,c=table();R=weights(c);out=drop()|AVOID;N=e.groupby('place').size();C=c.groupby('place').size();P=paths();key=[]
    for pg in range(12):
        fig=page(141,178);ax=canvas(fig)
        for b,p in enumerate(ROUTE[4*pg:4*pg+4]):
            q=c[(c.place==p)&c.id.isin(set(P))];q=q.sample(len(q),random_state=11);q=q[~q.id.isin(out)];q=q[once(q.id.tolist())].head(MAX).sort_values(['k','row','pairs','form','id'],ascending=[True,False,True,True,True]);y=178-44.6*b
            land=c.land[c.place==p].iloc[0];t=ax.text(0,y-2.4,p.replace("'",'\u2019'),fontsize=11,va='center');fig.canvas.draw();x=t.get_window_extent().transformed(ax.transData.inverted()).x1
            ax.text(x+2,y-2.45,land,fontsize=9.2,va='center',style='italic');ax.text(141,y-2.45,f"{N[p]:,}".replace(',','\u2009')+f" figures, {C[p]} clear; {said(R[p])}",fontsize=9.2,va='center',ha='right')
            u=band(ax,q.id.tolist(),q.row.tolist(),.4,y-6.2,140.2,35.3);key+=[(pg+1,p,i,k) for i,k in zip(q.id,q.k)];print(pg+1,p,len(q),round(u,1),said(R[p]))
        fig.savefig(f'deep/places/figs/atlas-{pg+1:02d}.pdf');fig.savefig(f'deep/places/figs/atlas-{pg+1:02d}.png',dpi=150);plt.close(fig)
    pd.DataFrame(key,columns=['page','place','id','k']).to_csv('deep/places/key.csv',index=False)
