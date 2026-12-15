"""GIF til plate I: formkartet fyller seg, stol for stol, 1500–2020. Gamle stolar blir grå."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.stats import rankdata
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, U = z['ids'], z['U']
d = META.set_index('id').loc[ids].reset_index(); n = len(d); aar = d.aar.values.astype(float)
W, H, M = 900, 720, 40
P = np.c_[rankdata(U[:, 0]) / n, 1 - rankdata(U[:, 1]) / n]
xy = np.c_[M + P[:, 0] * (W - 2 * M), M + 30 + P[:, 1] * (H - 2 * M - 30)]
sm = []
for i in range(n):
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    h = 26; w = max(1, int(round(m.shape[1] * h / m.shape[0])))
    sm.append(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255)
font = ImageFont.truetype(str(sorted(FONTAR.glob('*Regular*.ttf'))[0]), 34)
rammer = []
for t in list(range(1500, 2021, 5)) + [2020] * 12:
    L = np.zeros((H, W), np.float32)
    synleg = np.where(aar <= t)[0]
    for i in synleg[np.argsort(aar[synleg])]:
        alder = t - aar[i]
        a = 1.0 if alder < 10 else max(0.16, 0.75 * np.exp(-(alder - 10) / 60))
        m = sm[i]; h, w = m.shape; x0, y0 = int(xy[i, 0] - w / 2), int(xy[i, 1] - h / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if xb > xa and yb > ya:
            L[ya:yb, xa:xb] = np.maximum(L[ya:yb, xa:xb], m[ya - y0:yb - y0, xa - x0:xb - x0] * a)
    im = Image.fromarray((255 * (1 - L)).astype(np.uint8))
    ImageDraw.Draw(im).text((M, 14), f'{t}', fill=0, font=font)
    rammer.append(im.convert('P', palette=Image.ADAPTIVE, colors=32))
rammer[0].save(FIG / 'i_fylling.gif', save_all=True, append_images=rammer[1:], duration=110, loop=0, optimize=True)
print(len(rammer), 'rammer')
