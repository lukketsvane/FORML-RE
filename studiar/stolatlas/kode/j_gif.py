"""GIF til plate J: forma glid frå forfedrane til den kjende stolen. Morfing med signerte avstandsfelt."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt
from felles import *

res = json.load(open(FIG / 'j_resultat.json'))
cx = META.set_index('id').cx
S, B = 300, 250
def boks(oid):
    m = snu(sil(oid), cx[oid]); h, w = m.shape; k = B / max(h, w)
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    a = np.zeros((S, S), np.uint8); x0 = (S - im.width) // 2; y0 = S - 22 - im.height
    a[y0:y0 + im.height, x0:x0 + im.width] = np.asarray(im)
    return a > 127
def sdf(m): return edt(~m) - edt(m)
font = ImageFont.truetype(str(FONTAR / 'CrimsonPro-Regular.ttf'), 22)
fonti = ImageFont.truetype(str(FONTAR / 'CrimsonPro-Italic.ttf'), 18)
rammer = []
for namn in ['Breuer, B32', 'Eames, LCW', 'Opsvik, Tripp Trapp', 'Morrison, Ply-Chair', 'Panton']:
    line = res['liner'][namn][::-1]
    F = [sdf(boks(x['id'])) for x in line]
    for k in range(len(line)):
        seq = [(k, 0.0)] * 4 + ([(k, t) for t in np.linspace(0.1, 0.9, 7)] if k < len(line) - 1 else [(k, 0.0)] * 10)
        for kk, t in seq:
            f = F[kk] if t == 0 else (1 - t) * F[kk] + t * F[kk + 1]
            g = (f < 0).astype(np.float32)
            im = Image.fromarray((255 * (1 - g)).astype(np.uint8)).resize((2 * S, 2 * S), Image.LANCZOS)
            dr = ImageDraw.Draw(im)
            aar = line[kk]['aar'] if t < 0.5 else line[kk + 1]['aar']
            dr.text((16, 10), f'{aar:.0f}', fill=0, font=font)
            dr.text((2 * S - 16, 10), namn, fill=0, font=fonti, anchor='ra')
            rammer.append(im.convert('P', palette=Image.ADAPTIVE, colors=16))
rammer[0].save(FIG / 'j_morf.gif', save_all=True, append_images=rammer[1:], duration=70, loop=0, optimize=True)
print(len(rammer))
