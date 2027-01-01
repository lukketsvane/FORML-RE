"""V&A chairs cut out in two ways and read by one program: do they get as many limbs, one form, one side (row or not)? usage: check_vam.py part parts"""
import sys,glob,os,json;sys.path[:0]=['work',os.path.dirname(os.path.abspath(__file__))]
import cv2,pandas as pd;from cutout import *;from others import fitbox;from final import measure;from openothers import three
a,n=int(sys.argv[1]),int(sys.argv[2]);o=[]
for f in sorted(glob.glob('ext/museum/vam/*.jpg'))[a::n]:
    im=cv2.imread(f);r=shape(front(im,2));i=os.path.basename(f)[:-4]
    if r is None: continue
    b,s,e,d=r;m=measure(fitbox(b),lims=False)['m'][.033];o.append((i,s,e,d,int(m['k']),*three(m['N'],m['E'])))
json.dump(o,open(f'ext/museum/vam_{a}.json','w'));print(a,len(o))
