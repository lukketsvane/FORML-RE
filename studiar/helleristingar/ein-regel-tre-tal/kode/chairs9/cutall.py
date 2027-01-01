"""Cuts every fetched chair out of its photograph and keeps the shape. Reads no form. usage: cutall.py part parts"""
import sys,os,glob,json,time;sys.path[:0]=['work',os.path.dirname(os.path.abspath(__file__))]
import cv2;from cutout import *;from others import fitbox
a,n=int(sys.argv[1]),int(sys.argv[2]);I='ext/museum/img/';O='ext/museum/cut/';os.makedirs(O,exist_ok=True);idle=0
while idle<20:
    F=[f for f in sorted(glob.glob(I+'*.jpg')) if sum(map(ord,os.path.basename(f)))%n==a and not os.path.exists(O+os.path.basename(f)[:-4]+'.json')]
    if not F: idle+=1;time.sleep(6);continue
    idle=0
    for f in F[:40]:
        b=os.path.basename(f)[:-4];im=cv2.imread(f);r=None
        if im is not None:
            z=1100/max(im.shape[:2]);im=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) if z<1 else im;r=shape(front(im,2))
        if r is None: json.dump(None,open(O+b+'.json','w'));continue
        cv2.imwrite(O+b+'.png',(1-fitbox(r[0]))*255);json.dump(r[1:],open(O+b+'.json','w'))
print('done',a)
