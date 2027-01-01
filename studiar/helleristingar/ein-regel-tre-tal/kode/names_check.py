"""Does the check of the names (made on the silhouettes) move w? And painted against carved within one kind."""
import sys,json,time;sys.path.insert(0,'work')
from more_fn import *
D=load();E=pd.read_parquet('work/D.parquet',columns=['id','catalogue','seen']);assert E.id.is_unique or True;print('ids unique',E.id.is_unique)
K=pd.read_parquet('work/D.parquet',columns=['catalogue','seen']);D['catalogue']=K.catalogue.reindex(D.index);D['seen']=K.seen.reindex(D.index)
C=D[D.clear];print(C.seen.value_counts(dropna=False).head(12).to_dict())
R={}
for m,nm in (('anthropomorph','people'),('caprid','goats'),('quadruped_other','other four-legged'),('bronze_age_ship','ships')):
    a=C[C.catalogue==m];print(f"\n{nm}: catalogue's name {len(a)}, checked name {int((C.mclass==m).sum())}; of the catalogue's own, now called",a.mclass.value_counts().head(5).to_dict())
    for t,q in (("catalogue's names as they stand",a),('name borne out',C[C.mclass==m]),("catalogue's name, not borne out",a[a.mclass!=m]),('borne out, but another name in the catalogue',C[(C.mclass==m)&(C.catalogue!=m)])):
        if len(q)<20: continue
        X=bykey(q,'place');w=fitw(X.sum(0))[0][0];l,h=lim(X);s6=X.sum(0)[SL[6]];c=npairs(6);print(f"   {t:46s} n {len(q):5d} places {len(X):4d} w {w:.3f} [{l:.3f}-{h:.3f}] | six limbs: three pairs {int(s6[c==3].sum())} of {int(s6.sum())} = {100*s6[c==3].sum()/s6.sum():.1f}%");R[nm+'|'+t]=(len(q),float(w),float(l),float(h))
a=C[(C.technique=='painting')];print('\npainted needs no name: n',len(a))
br=C.source.str.lower().str.contains('brandberg');a=C[(C.catalogue=='anthropomorph')&~br];X=bykey(a,'place');l,h=lim(X);print("people by the catalogue, no Brandberg n",len(a),'w',fitw(X.sum(0))[0][0].round(3),[round(float(l),3),round(float(h),3)]);R['people|catalogue, no Brandberg']=(len(a),float(fitw(X.sum(0))[0][0]),float(l),float(h))
print('\nPAINTED AGAINST CARVED, other four-legged animals and people: difference in ln w, places resampled')
C=C.assign(tech=np.where(C.technique=='painting','painted',np.where(C.technique=='engraved_and_painted','both','carved')));r=np.random.default_rng(34)
for m,nm in (('quadruped_other','other four-legged'),('anthropomorph','people')):
  for col in ('mclass','catalogue'):
    P=bykey(C[(C[col]==m)&(C.tech=='painted')],'place');Q=bykey(C[(C[col]==m)&(C.tech=='carved')],'place');wp=fitw(r.multinomial(len(P),np.ones(len(P))/len(P),size=4000)@P)[0];wq=fitw(r.multinomial(len(Q),np.ones(len(Q))/len(Q),size=4000)@Q)[0];d=np.log(wp/wq);print(f"{nm:18s} {col:9s} painted {fitw(P.sum(0))[0][0]:.3f} (n {int(P.sum())}) carved {fitw(Q.sum(0))[0][0]:.3f} (n {int(Q.sum())}) ratio {fitw(P.sum(0))[0][0]/fitw(Q.sum(0))[0][0]:.2f} [{np.exp(np.percentile(d,2.5)):.2f}-{np.exp(np.percentile(d,97.5)):.2f}]")
json.dump(R,open('work/names.json','w'),indent=1)
