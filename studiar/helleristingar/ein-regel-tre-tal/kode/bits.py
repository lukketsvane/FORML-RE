"""What a shared form is worth as evidence, in bits; and how the information on form is spent."""
import sys,json;sys.path.insert(0,'work')
from base import *
b={}
for k in range(6,13):
    p=LAW[k];b[k]=dict(least=float(-np.log2(p.max())),mean=float(-(p*np.log2(p)).sum()),most=float(-np.log2(p.min())),same=float((p**2).sum()),forms=len(p))
    print(k,{q:round(v,2) for q,v in b[k].items()})
# more limbs beyond the table: chance that two figures with k limbs share form by the count
json.dump(b,open('work/bits.json','w'))
