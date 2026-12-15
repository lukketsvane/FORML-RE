"""Prøvekøyring av analysen på simulerte makarar. Bruk: python3 sjekk.py > sjekk.txt
A  stor nullkøyring (γ = 0): γ̂ skal liggje innanfor ±0,05 i båe verktøy
B  planta drag (γ = 0,1): skal finnast i båe verktøy
C  feil erklært grammatikk, som i tørrkøyringa i artikkelen (7.4): makarane brukar dei to spegelstempla tre gonger så ofte som erklært.
   Venta: erklært grammatikk gjev ein falsk negativ rest i stempelet, og grammatikken målt i kalibreringa rettar han
D  200 små forsøk à 250 makarar: kor ofte regelen «γ > 0 i båe verktøy» slår til med og utan planta drag
E  ulik smak mellom makarar: designeffekten skal stige over 1
F  20 000 makarar (160 000 band per verktøy), γ = 0: γ̂ skal liggje nær null om estimatoren er forventingsrett
G  60 nullforsøk à 400 like makarar: kor mykje designeffekten sviv av seg sjølv"""
import numpy as np
import modell as m
from simuler import lag_okt
from analyse import TOOLS, gamma, gamma_jk, malt_grammatikk, designeffekt

def forsok(g, n, **kw): return [lag_okt(g, **kw) for _ in range(n)]
def linje(okter, kva="erklart"):
    ut = []
    for t in TOOLS:
        mu = m.MU[t] if kva == "erklart" else malt_grammatikk(okter, t)[0]
        gh, se = gamma_jk(okter, t, mu / mu.sum()); ut.append(f"{t} {gh:+.3f} [{gh - 1.645 * se:+.3f}, {gh + 1.645 * se:+.3f}]")
    return "  ".join(ut)

g = np.random.default_rng(20261214)
print("A  γ = 0, 1000 makarar, 8000 band per verktøy:      ", linje(forsok(g, 1000)))
print("B  γ = 0,1, 1000 makarar:                            ", linje(forsok(g, 1000, gamma=0.1)))
SKEIV = [3.0 if p["name"] in ("mirror_v", "mirror_hv") else 1.0 for p in m.prog]
C = forsok(g, 1000, pi=SKEIV)
print("C  γ = 0, skeiv stempelbruk, erklært grammatikk:     ", linje(C))
print("C  same økter, grammatikk målt i kalibreringa:       ", linje(C, "malt"))
for gam in (0.0, 0.1):
    treff = {t: 0 for t in TOOLS}; baae = 0; R = 200
    for _ in range(R):
        ok = forsok(g, 250, gamma=gam); s = []
        for t in TOOLS:
            gh, se = gamma_jk(ok, t, m.MU[t]); s.append(gh - 1.645 * se > 0); treff[t] += s[-1]
        baae += all(s)
    print(f"D  γ = {gam}: 200 forsøk à 250 makarar (2000 band per verktøy). γ > 0 funne i stempel {100 * treff['stempel'] / R:.1f} %, sting {100 * treff['sting'] / R:.1f} %, båe {100 * baae / R:.1f} %")
for sd in (0.0, 0.8):
    ok = forsok(g, 400, sd_smak=sd)
    print(f"E  spreiing i smak {sd}: designeffekt stempel {designeffekt(ok, 'stempel')[0]:.2f}, sting {designeffekt(ok, 'sting')[0]:.2f}")
stor = forsok(g, 20000)
print("F  γ = 0, 160 000 band per verktøy:                  ", "  ".join(f"{t} {gamma(np.array([b['flis'] for o in stor for b in o['band'] if b['verktoy'] == t and b['oppgave'] == 'prod']), m.MU[t], t):+.4f}" for t in TOOLS))
de = {t: [] for t in TOOLS}
for _ in range(60):
    ok = forsok(g, 400)
    for t in TOOLS: de[t].append(designeffekt(ok, t)[0])
print("G  designeffekt i 60 nullforsøk:                     ", "  ".join(f"{t} snitt {np.mean(de[t]):.2f}, størst {max(de[t]):.2f}" for t in TOOLS))
