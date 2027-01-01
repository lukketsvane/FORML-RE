"""the middle lines of every limb, of goats and other four-legged figures, for the test and the pictures (both halves are kept, only half 0 is looked at)"""
from g import *
import pickle
D=pd.concat([herd(0),herd(1)]);D=D[~D.only_atlas];want=dict(zip(D.i.astype(int),D.id));o={}
for a in range(4):
    for r in pickle.load(open(f'work/g/{a}.pkl','rb')):
        if r['i'] in want and r.get('L') and 'ord' in r:
            p={int(t):j for j,t in enumerate(r['ord'])};q=sorted((p[int(l['tip'])],int(l['base']),float(l['p']),float(l['w']),l['X'].astype(np.float32)) for l in r['L'] if int(l['tip']) in p) if len({p.get(int(l['tip'])) for l in r['L']})==len(r['L']) else [] 
            if q: o[want[r['i']]]=q
pickle.dump(o,open('deep/goats/limbs.pkl','wb'));print(len(want),len(o))
