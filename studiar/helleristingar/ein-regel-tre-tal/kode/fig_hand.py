"""The hand at work. a, b: two sketches stroke by stroke, the new stroke in black. c: how often a new limb lands beside an earlier one, against chance. d: the habit belongs to the figure."""
import sys,json,pickle;sys.path.insert(0,'work')
import pandas as pd
from draw import *
def frames(ax,key,K,T,y,W,s,maxn=7,x0=0):
    w,d=K[key];J=sorted(T[T.key==key].j)[-maxn:];X=np.vstack([np.c_[q[0],q[1]] for q in d[:J[-1]]]).astype(float);lo,h=X.min(0),X.max(0);c=(lo+h)/2;z=s/(h-lo).max();cw=(W-x0)/len(J)
    for i,j in enumerate(J):
        x=x0+(i+.5)*cw
        for t,q in enumerate(d[:j]):
            P=(np.c_[q[0],q[1]]-c)*[z,-z]+[x,y];ax.plot(P[:,0],P[:,1],color=INK if t==j-1 else '#a8a8a8',lw=1.9 if t==j-1 else 1.,solid_capstyle='round',solid_joinstyle='round',zorder=3 if t==j-1 else 2)
    return w,len(J)
def axes(fig,x,y,w,h):
    W,H=fig.get_size_inches()/MM;a=fig.add_axes([x/W,y/H,w/W,h/H]);[a.spines[s].set_visible(False) for s in ('top','right')];a.tick_params(length=2.2,width=.5,labelsize=9.5);return a
if __name__=='__main__':
    K=pickle.load(open('work/stroke_pick.pkl','rb'));T=pd.concat([pd.read_pickle('work/o_choice.pkl'),pd.read_pickle('work/o_new_steps.pkl')]);H=pd.read_pickle('work/stroke_table.pkl');keys=[k for k in H.index if k in K]
    W,Ht=141,114;fig=page(W,Ht);ax=canvas(fig)
    for t,y in (('a  Again',Ht-.5),('b  Anywhere',Ht-24)): ax.text(0,y,t,fontsize=10.5,weight='semibold',va='top')
    print(frames(ax,keys[0],K,T,Ht-13.5,W,17),frames(ax,keys[25],K,T,Ht-37.5,W,17))
    ax.text(0,Ht-52,'c  How far back',fontsize=10.5,weight='semibold',va='top');ax.text(78,Ht-52,'d  Whose habit',fontsize=10.5,weight='semibold',va='top')
    Q=json.load(open('work/lags_all.json'));A=axes(fig,12,12,50,41);A.axhline(1,color=INK,lw=.6,ls=(0,(4,3)));A.text(3.02,1.04,'equal chance',ha='center',va='bottom',fontsize=9.5);x=[1,2,3,4]
    for l in Q['by lag'][:4]: A.plot([l['ago']]*2,[l['lo'],l['hi']],color=INK,lw=.8,zorder=3);A.plot(l['ago'],l['times'],'o',ms=5,mfc=INK,mec='white',mew=.5,zorder=4)
    A.set_xlim(.6,4.45);A.set_ylim(0,1.9);A.set_xticks(x);A.set_yticks([0,.5,1,1.5],['0','.5','1','1.5']);A.set_xlabel('beside the limb drawn so many limbs ago',fontsize=9.5,labelpad=2);A.set_ylabel('times chance',fontsize=9.5,labelpad=3)
    B=axes(fig,92,12,46,41)
    for i,k in enumerate(('elsewhere','beside')):
        v=Q['after'][k];c=100*v['chance'];B.plot([i-.24,i+.24],[c,c],color=INK,lw=.7,ls=(0,(4,3)),zorder=2);B.plot([i,i],[100*v['lo'],100*v['hi']],color=INK,lw=.8,zorder=3);B.plot(i,100*v['seen'],'o',ms=5,mfc=INK,mec='white',mew=.5,zorder=4)
    B.text(.5,22.8,'chance',ha='center',va='center',fontsize=9.5);B.set_xticks([0,1],['elsewhere','beside the last']);B.set_xlim(-.55,1.55);B.set_ylim(0,69);B.set_yticks([0,20,40,60]);B.set_xlabel('where the previous limb went',fontsize=9.5,labelpad=2);B.set_ylabel('beside the last, of 100',fontsize=9.5,labelpad=3)
    fig.savefig('work/figs/hand.pdf');fig.savefig('work/figs/hand.png',dpi=130)
