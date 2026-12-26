"""The four columns of the ruler (fig_ruler.py) laid along the foot of the openers of the parts, near at the left and far at the right. python deep/reach/fig_strips.py"""
from fig_ruler import *
LAB=['the next\nstroke','two\nstrokes on','three\nstrokes on','on one\nsheet','on the\nnext sheet','to\n100 km','to\n400 km','to\n1\u2009000 km','farther']
if __name__=='__main__':
    o=json.load(open('deep/reach/outboth.json'));V,F=columns(o);W,H,c=141,25.4,21.5;s=W/9;m=16.6
    for n,v,f in zip(('hand','eye','heart','itself'),V,F):
        fig=page(W,H);ax=canvas(fig)
        for j,l in enumerate(LAB):
            x=j*s;on=np.isfinite(v[j]);ax.text(x+s/2,7.4,l,ha='center',va='top',fontsize=9,linespacing=1.02,color=INK if on else '#b4b4b4')
            if not on: continue
            w,g=v[j]*c,min(v[j],f)*c;ax.add_patch(plt.Rectangle((x-.02,m-w/2),s+.04,w,color=INK,lw=0,zorder=3));ax.add_patch(plt.Rectangle((x-.02,m-g/2),s+.04,g,color=GREY,lw=0,zorder=3.2));ax.text(x+s/2,m-.1,'%d'%round(100*v[j]),ha='center',va='center',fontsize=9.6,zorder=5)
        fig.savefig(f'deep/reach/figs/strip-{n}.pdf');fig.savefig(f'deep/reach/figs/strip-{n}.png',dpi=110);plt.close(fig)
