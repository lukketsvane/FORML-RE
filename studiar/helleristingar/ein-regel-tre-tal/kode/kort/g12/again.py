"""Four plates of the long edition, drawn again for the short one. Each is the old program with a few words changed: a runner without a head gives way to an antelope (six), carvings that were traced in coarse steps are drawn without the steps (walk, twins), four pairs with a figure that the edge of a book page has cut give way to whole ones (twins),
and the limb that has gone is a darker grey (chain)."""
import sys
from matplotlib.path import Path
def even(ax,fid,x,y,size,color='#111111',flip=False):
    """draw.soft, which smooths only what was traced in steps of a pixel, with a mirror"""
    from draw import soft
    soft(ax,fid,0,0,size,color);p=ax.patches[-1];q=p.get_path();p.set_path(Path(q.vertices*[-1 if flip else 1,1]+[x,y],q.codes))
def light(fig,n):
    """the plate with no more points than the page can show"""
    import subprocess;fig.savefig(f'g12/new/{n}_full.pdf');subprocess.run([sys.executable,'g12/thin.py',f'g12/new/{n}_full.pdf',f'g12/new/{n}.pdf'],check=True)
E={'work/fig_six.py':[('56797','71351'),("fig.savefig('work/figs/six.pdf');fig.savefig('work/figs/six.png',dpi=150)","light(fig,'six')")],
 'deep/twins/fig_walk.py':[('figure(ax,','even(ax,'),("fig.savefig('deep/twins/figs/walk.pdf');fig.savefig('deep/twins/figs/walk.png',dpi=150)","light(fig,'walk')")],
 'deep/twins/fig_twins.py':[('figure(ax,','even(ax,'),('413-14504','11986-14501'),('344-11521','8650-10369'),('8078-11071','1929-14271'),('7089-8093','3529-8155'),("fig.savefig('deep/twins/figs/twins.pdf');fig.savefig('deep/twins/figs/twins.png',dpi=150)","light(fig,'twins')")],
 'work/fig_chain.py':[("fig.savefig('work/figs/chain.pdf');fig.savefig('work/figs/chain.png',dpi=150)","fig.savefig('g12/new/chain.pdf')")]}
f=sys.argv[1];sys.argv=sys.argv[1:];sys.path[:0]=['work','deep/twins'];t=open(f,encoding='utf8').read()
for a,b in E[f]: assert a in t,a;t=t.replace(a,b)
if 'chain' in f:
    import types;g=types.ModuleType('grow');sys.modules['grow']=g;exec(compile(open('work/grow.py',encoding='utf8').read().replace("'#cfcfcf'","'#aeaeae'"),'work/grow.py','exec'),g.__dict__)
exec(compile(t,f,'exec'),{'__name__':'__main__','__file__':f,'even':even,'light':light})
