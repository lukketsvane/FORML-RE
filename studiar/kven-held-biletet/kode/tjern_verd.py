"""Ei oppdikta teikning der fasiten er kjend: kor stor del av haldet forma syner, er lagt inn for hand.

Ein figur har eit synleg motiv og ein synleg storleik, og noko usynleg: kven som passar han, og når dei søv.
"""
import numpy as np, numba as nb
B=2000; KVIT=15; H=3_600_000; MIN=60_000; SLUTT=int(82*H); OPNA2=int(54.3*H)
def sig(x): return 1/(1+np.exp(-x))

def motiv(g,K=48):
    """K fargerutenett 48x48 som vert gjentekne."""
    ut=np.zeros((K,48,48),np.uint8); yy,xx=np.mgrid[:48,:48]
    for m in range(K):
        pal=g.choice([c for c in range(32)],4,replace=False); typ=m%8; w=int(g.choice([2,3,4,6]))
        if typ==0: a=np.zeros((48,48),int)
        elif typ==1: a=(yy//w)%2
        elif typ==2: a=(xx//w)%3
        elif typ==3: a=((yy//w)+(xx//w))%2
        elif typ==4: a=((yy+xx)//w)%2
        elif typ==5: a=((yy%8==3)&(xx%8==3)).astype(int)
        elif typ==6:
            s=g.integers(0,4,(8,4)); s=np.concatenate([s,s[:,::-1]],1); a=np.tile(s,(6,6))
        else: a=np.tile(g.integers(0,3,(12,12)),(4,4))
        ut[m]=pal[a]
    return ut

def lag(frø, vekter=(.25,.10,.45,.20), sigma=1.9, mu=0.0, n_ror=5_000_000, n_aatak=5000, maal_andel=.05, aatak_ned=1.0, jamn=False):
    g=np.random.default_rng(frø); M=motiv(g); K=len(M)
    a,b,c,d=np.sqrt(np.array(vekter))
    # figurar: 40x40-celler, somme delte i 20x20, somme slegne saman til 80x80
    fig=-np.ones((B,B),np.int32); J=[]
    for Y in range(0,B,80):
        for X in range(0,B,80):
            u=g.random()
            if u<.25: J.append((Y,X,80))
            else:
                for y in (Y,Y+40):
                    for x in (X,X+40):
                        if g.random()<.35: J+= [(y+i,x+j,20) for i in (0,20) for j in (0,20)]
                        else: J.append((y,x,40))
    J=np.array(J); n=len(J)
    for j,(y,x,s) in enumerate(J): fig[y:y+s,x:x+s]=j
    mot=g.integers(0,K,n); gm=g.standard_normal(K); gm=(gm-gm.mean())/gm.std()
    stor=np.select([J[:,2]==20,J[:,2]==40],[-1.3,0.0],1.3)
    vekt=J[:,2]**2
    stor=(stor-np.average(stor,weights=vekt)); stor/=np.sqrt(np.average(stor**2,weights=vekt))
    u=g.standard_normal(n); fase=g.random(n)*24*H
    design=np.zeros((B,B),np.uint8); yy,xx=np.mgrid[:B,:B]
    design=M[mot[fig],(yy-J[fig,0])%48,(xx-J[fig,1])%48]
    def logit(j,t): return mu+sigma*(a*gm[mot[j]]+b*stor[j]+c*u[j]+d*np.sqrt(2)*np.cos(2*np.pi*(t-fase[j])/(24*H)))
    ny=(yy>=1000)&(xx>=1000)       # kvadranten som opnar seint og står jomfrueleg
    S=[]
    def legg(t,p,c,u): S.append((t.astype(np.int64),p.astype(np.int64),c.astype(np.int64),u.astype(np.int64)))
    nU=3_000_000
    # fyrste teikning, ikkje i den nye kvadranten
    p=np.flatnonzero(~ny); legg(g.integers(0,3*H,len(p)),p,design.ravel()[p],g.integers(0,nU,len(p)))
    lam=np.exp(0.9*g.standard_normal(n)) if not jamn else np.ones(n)
    wj=lam*vekt*(~ny[J[:,0],J[:,1]]); wj=wj/wj.sum()
    j=g.choice(n,n_ror,p=wj); t=(4*H+g.random(n_ror)*(SLUTT-5*H)).astype(np.int64)
    py=J[j,0]+(g.random(n_ror)*J[j,2]).astype(int); px=J[j,1]+(g.random(n_ror)*J[j,2]).astype(int)
    raid=np.zeros(n_ror,bool)
    # åtak
    R=[]
    ja=g.choice(n,n_aatak,p=wj); ta=4*H+g.random(n_aatak)*(SLUTT-5*H); m=g.integers(30,200,n_aatak); fa=g.integers(0,32,n_aatak)
    jj=np.repeat(ja,m); tt=np.repeat(ta,m)+g.random(m.sum())*8*MIN; ff=np.repeat(fa,m)
    cy=np.repeat(g.random(n_aatak),m); cx=np.repeat(g.random(n_aatak),m)
    s=J[jj,2]; ry=J[jj,0]+np.clip(cy*s+g.normal(0,5,len(jj)),0,s-1).astype(int); rx=J[jj,1]+np.clip(cx*s+g.normal(0,5,len(jj)),0,s-1).astype(int)
    j=np.r_[j,jj]; t=np.r_[t,tt.astype(np.int64)]; py=np.r_[py,ry]; px=np.r_[px,rx]; raid=np.r_[raid,np.ones(len(jj),bool)]
    p=py*B+px; c0=design.ravel()[p]
    c1=(c0+g.integers(1,32,len(p)))%32; c1[len(raid)-len(jj):]=np.where(ff==c0[len(raid)-len(jj):],(ff+1)%32,ff)
    hold=sig(logit(j,t)-aatak_ned*raid)
    uu=g.integers(0,nU,len(p)); legg(t,p,c1,uu)
    Y=g.random(len(p))<hold
    att=t+np.where(Y,g.integers(10_000,9*MIN,len(p)),(10*MIN+g.exponential(70*MIN,len(p))).astype(np.int64))
    med=Y|(g.random(len(p))<.93)
    legg(att[med],p[med],c0[med],nU+j[med]*40+g.integers(0,40,med.sum()))
    # blinde målarar: set fargen til figuren kvar som helst i figuren, om han trengst eller ikkje
    flate=np.flatnonzero((mot%8==0)&(wj>0)); flate=flate[g.random(len(flate))<.5]
    for f in flate:
        y,x,s=J[f]; nn=int(maal_andel*s*s*(SLUTT-5*H)/(10*MIN))
        pp=(y+g.integers(0,s,nn))*B+x+g.integers(0,s,nn); legg(4*H+(g.random(nn)*(SLUTT-5*H)).astype(np.int64),pp,design.ravel()[pp],g.integers(0,nU,nn))
    # jomfrueleg kvadrant: einsame strekar på kvitt, og litt tilfeldig kvitt
    q=np.flatnonzero(ny); nn=400_000; pp=g.choice(q,nn); legg(OPNA2+MIN+(g.random(nn)*(SLUTT-OPNA2-20*MIN)).astype(np.int64),pp,g.integers(0,15,nn),g.integers(0,nU,nn))
    nn=int(.004*len(q)*(SLUTT-OPNA2)/(10*MIN)); pp=g.choice(q,nn); legg(OPNA2+(g.random(nn)*(SLUTT-OPNA2)).astype(np.int64),pp,np.full(nn,KVIT),g.integers(0,nU,nn))
    T,P,C,U=[np.concatenate([s[i] for s in S]) for i in range(4)]
    ok=(T>=0)&(T<SLUTT); T,P,C,U=T[ok],P[ok],C[ok],U[ok]
    o=np.argsort(T,kind='stable'); T,P,C,U=T[o].astype(np.uint32),P[o].astype(np.uint32),C[o].astype(np.uint8),U[o].astype(np.uint32)
    opna=np.zeros(B*B,np.int64); opna[ny.ravel()]=OPNA2
    fas=dict(J=J,fig=fig.ravel(),mot=mot,gm=gm,stor=stor,u=u,fase=fase,abcd=(a,b,c,d),mu=mu,sigma=sigma,design=design.ravel(),malar=np.isin(np.arange(n),flate))
    return T,P,C,U,opna,nU+n*40+41,fas
def sant_hald(f,p,t):
    a,b,c,d=f['abcd']; j=f['fig'][p]
    return sig(f['mu']+f['sigma']*(a*f['gm'][f['mot'][j]]+b*f['stor'][j]+c*f['u'][j]+d*np.sqrt(2)*np.cos(2*np.pi*(t-f['fase'][j])/(24*H)))), j
