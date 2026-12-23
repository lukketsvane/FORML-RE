"""Part 3 of test.py with the numbers of limbs kept: equal_both.py 0|1 writes deep/size/equal<h>.npy (limbs of the small and the large figure as carved, and with lines equally broad)"""
import sys;src=open('deep/size/test.py').read();a=src.index('# 2 which was larger');b=src.index('# 3 the large figure');src=src[:a]+src[b:]
src=src.replace("o=np.array(o,float);","o=np.array(o,float);np.save(f'deep/size/equal{H}.npy',o);print('mean limbs, small, large, small, large',o.mean(0).round(3));");exec(src)
