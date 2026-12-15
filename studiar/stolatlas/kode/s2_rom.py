"""s2: formrommet. 64x64-silhuettar (spegla etter tyngda, lett utjamna) -> PCA 40 -> UMAP 2D og k-nærmaste.

Ut: $UT/rom.npz  (ids, X = PCA-koordinatar, U = UMAP 2D, nn = 15 nærmaste, dn = avstandar)
"""
import numpy as np
from scipy.ndimage import gaussian_filter
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors
import umap
from felles import *

d = META[META.ok].reset_index(drop=True)
A = []
for _, r in d.iterrows():
    a = R64[r.id]
    a = a[:, ::-1] if r.cx > 0.5 else a
    A.append(gaussian_filter(a, 0.8).ravel())
A = np.array(A)
pca = PCA(40, random_state=SEED).fit(A)
X = pca.transform(A)
nn = NearestNeighbors(n_neighbors=16).fit(X)
dn, ix = nn.kneighbors(X)
U = umap.UMAP(n_neighbors=15, min_dist=0.05, random_state=SEED).fit_transform(X)
np.savez_compressed(UT / 'rom.npz', ids=d.id.values, X=X, U=U, nn=ix[:, 1:], dn=dn[:, 1:], A=A.astype(np.float16),
                    var=pca.explained_variance_ratio_)
print(len(d), 'stolar; forklart varians 40 PCA:', pca.explained_variance_ratio_.sum().round(3))
