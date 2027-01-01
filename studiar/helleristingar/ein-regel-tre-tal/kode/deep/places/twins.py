"""is it the same figure traced twice? small pictures of the figures, thickened by one point, and how much of two of them overlaps"""
import sys;sys.path[:0]=['work','deep/places']
import numpy as np
from draw import outline
from PIL import Image,ImageDraw,ImageChops
from scipy.ndimage import binary_dilation
def bits(fid,n=40):
    a=Image.new('1',(4*n,4*n))
    for p in outline(fid):
        if len(p)<3: continue
        b=Image.new('1',a.size);ImageDraw.Draw(b).polygon([((x+.5)*(4*n-8)+4,(.5-y)*(4*n-8)+4) for x,y in p],fill=1);a=ImageChops.logical_xor(a,b)
    m=np.asarray(a,float).reshape(n,4,n,4).mean((1,3))>.12;return binary_dilation(m).ravel()
def overlap(B):
    B=B.astype(np.float32);i=B@B.T;s=B.sum(1);return i/(s[:,None]+s-i)
