import sys;sys.path.insert(0,'deep/size')
from thick import *
from eye import o as M
from skimage.measure import find_contours
from scipy.ndimage import gaussian_filter
def broad(fid,share,N=1400):
    """outlines (longest side 1, centred, y up) of a figure thickened by share of its length on every side"""
    im=raster([p*[1,-1] for p in outline(fid)],N);r=share*(N-16);p=int(r)+20;im=np.pad(im,p);D=cv2.distanceTransform(1-im,cv2.DIST_L2,5)-cv2.distanceTransform(im,cv2.DIST_L2,5);F=gaussian_filter(D.astype(float),4);C=[c[:,::-1] for c in find_contours(F,max(r,.0))];C=[c for c in C if abs(area(c))>150];X=np.vstack(C);lo,hi=X.min(0),X.max(0);s=(hi-lo).max();c=(lo+hi)/2;return [(q-c)/s*[1,-1] for q in C]
def put(ax,P,x,y,size,color=INK): ax.add_patch(PathPatch(compound([p*size+np.array([x,y]) for p in P]),facecolor=color,edgecolor='none',zorder=3))
