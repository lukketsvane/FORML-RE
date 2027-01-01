import numpy as np
def alpha(H):
    """weight of an inner stretch against a limb, from single steps"""
    ni=np.array([sum(r[1] for r in R) for R in H.R],float);no=np.array([len(R) for R in H.R])-ni;y=np.array([any(r[1] and r[4] for r in R) for R in H.R]);m=ni>0;f=lambda x:-np.log(np.where(y[m],ni[m]*x,no[m]*(1-x))/(ni[m]*x+no[m]*(1-x))).sum();g=np.linspace(.02,.98,481);return float(g[np.argmin([f(x) for x in g])]),int(m.sum())
