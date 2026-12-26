"""The numbers of the paper: both halves of the rocks together, after the second had been opened.
python deep/reach/both.py, then the same with hand, eye, beside, heart, one at a time (heart takes 6 GB), then with join"""
from test import *
import pickle
if __name__=='__main__':
    if len(sys.argv)<2:
        d=table(None);X=look(d)[1];t=twice(d,X);print('both halves',len(d),'figures, drawn twice',int(t.sum()));d,X=d[~t].reset_index(drop=True),X[~t];d.to_pickle('deep/reach/d.pkl');np.save('deep/reach/X.npy',X.astype(np.float32));t=pd.concat([pd.read_pickle(f'deep/ships/t{h}.pkl') for h in (0,1)],ignore_index=True);t.to_pickle('deep/ships/tboth.pkl');print(len(d),'figures on',d.name.nunique(),'rocks and pages,',d.rock.nunique(),'sheets,',d.mclass.nunique(),'kinds,',d.country.nunique(),'countries')
    elif sys.argv[1]=='join':
        o={}
        for k in ('hand','eye','beside','heart'): o.update(json.load(open(f'deep/reach/both_{k}.json')))
        o['few'],o['many']=o['people 6-8'],o['people 8-12'];json.dump(o,open('deep/reach/outboth.json','w'))
    else:
        d=pd.read_pickle('deep/reach/d.pkl');X=np.load('deep/reach/X.npy');k=sys.argv[1];o={}
        if k=='hand': o=hand('both',d)
        if k=='eye': o=eye(d,X)
        if k=='beside': o['beside']=beside(d,X)
        if k=='heart':
            o=heart(d)
            for n,v in KINDS.items():
                p=d[d.mclass.isin(v)];print(n)
                for lo,hi in ((6,8),(8,12)): o[f'{n} {lo}-{hi}']=share(p,lo,hi)
            o['dealt']=dealt(d)
        json.dump({a:np.asarray(b,float).tolist() for a,b in o.items()},open(f'deep/reach/both_{k}.json','w'))
