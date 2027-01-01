"""One ship from Skindelsroed in Askum: 24 limbs in a row as the program reads it, a few more by eye."""
import sys;sys.path[:0]=['work','v11']
from eight import *
if __name__=='__main__':
    f='shfa-122461-c207';Z=full(f,.0004,.00002);X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=141./(hi-lo)[0];h=(hi-lo)[1]*s;fig=page(141.,h+.4);ax=canvas(fig);ax.add_patch(PathPatch(solid([(p-(lo+hi)/2)*s+[70.5,h/2+.2] for p in Z]),facecolor=INK,edgecolor='none'));save(fig,'long',110)
