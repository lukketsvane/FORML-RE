"""s1: kvalitetsflagg for silhuettane. Ingen rad vert sletta; flagga seier kva som gjeld.

K1  éin stol: høgst éin komponent over 15 % av den største, og høgst 12 komponentar i alt
K2  vaksenstol og gyldige mål (R5, R6 i analyse/04_reinsa_tabell.py)
K3  sideforholdet i biletet passar med katalogmåla: h/w i px ligg mellom 0,75·H/max(B,D) og 1,3·H/min(B,D)
K4  datert (aar_fraa finst); aar = midt i dateringa når ho er 60 år eller kortare, elles aar_fraa
ok  = K1 og K4;  ok_cm = ok og K2 og K3
"""
import os, numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as ndi

UT = os.environ.get('UT', '/home/claude/stol')
m = pd.read_csv(f'{UT}/meta.csv')
nk, andre = [], []
for oid in m.id:
    a = ~np.asarray(Image.open(f'{UT}/sil/{oid}.png').convert('1'))
    lab, n = ndi.label(a)
    ar = np.sort(ndi.sum(a, lab, range(1, n + 1)))[::-1] if n else np.array([0])
    nk.append(n); andre.append(ar[1] / ar[0] if n > 1 else 0.0)
m['n_komp'], m['andre_komp'] = nk, andre
m['K1'] = (m.andre_komp <= 0.15) & (m.n_komp <= 12)
m['K2'] = (m.vaksenstol == 1) & (m.maal_ok == 1)
asp = m.h_px / m.w_px
lo = 0.75 * m.H / np.maximum(m.B, m.D)
hi = 1.3 * m.H / np.minimum(m.B, m.D)
m['K3'] = (asp >= lo) & (asp <= hi)
m['K4'] = m.aar_fraa >= 1200
m['ok'] = m.K1 & m.K4
m['ok_cm'] = m.ok & m.K2 & m.K3
til = m.aar_til.where(m.aar_til >= m.aar_fraa)          # aar_til = 0 tyder manglande
m['aar'] = np.where(til.notna() & (til - m.aar_fraa <= 60), (m.aar_fraa + til.fillna(m.aar_fraa)) / 2, m.aar_fraa)
m.to_csv(f'{UT}/meta.csv', index=False)
print('i alt', len(m), '| K1', m.K1.sum(), '| K2', m.K2.sum(), '| K3', (m.K2 & m.K3).sum(), '| ok', m.ok.sum(), '| ok_cm', m.ok_cm.sum(),
      '| ok_cm med sete', (m.ok_cm & (m.sete_ok == 1)).sum())
