"""Les økter frå Bandverkstaden og fører rekneskap.
Bruk: python3 analyse.py okter/*.json
Dette er pilotanalyse. Vektene for motorkostnad og landskap er modellen sine plasshaldarar, så γ̂ frå ekte økter er ikkje ei prøve."""
import json, re, sys
import numpy as np
import modell as m
from simuler import grammatikk, fo

TOOLS = ("stempel", "sting"); PROGID = [p["name"] for p in m.prog]
MIN_MAKARAR, MIN_BAND = 3, 100          # under dette vert ikkje γ̂ rekna ut

def les(stiar):
    okter = [json.load(open(s)) for s in stiar]
    for o in okter:
        for b in o["band"]:
            assert b["K"] == m.K[b["flis"]], f"K i fila stemmer ikkje med modellen (økt {o['id']})"
    return okter

def band(okter, tool, oppg):
    return [(i, b) for i, o in enumerate(okter) for b in o["band"] if b["verktoy"] == tool and b["oppgave"] == oppg]

def malt_grammatikk(okter, tool):
    """Grunnfordelinga målt i kalibreringa: fyllsannsyn per rute (sting) eller per bane (stempel), og kor ofte kvart stempel vert brukt."""
    kal = [b for _, b in band(okter, tool, "kal")]
    if tool == "sting":
        p = sum(b["fyll"] for b in kal) / (m.NC * len(kal)); return grammatikk(tool, p), p, None
    s = [PROGID.index(b["stempel"]) for b in kal]
    p = sum(fo[i][b["flis"]] for i, b in zip(s, kal)) / sum(m.prog[i]["o"] for i in s)
    pi = (np.bincount(s, minlength=len(PROGID)) + 1) / (len(s) + len(PROGID))
    return grammatikk(tool, p, pi), p, pi

def gamma(flisar, mu, tool):
    lb = np.log(np.maximum(mu, 1e-300)) - (m.A_COST * m.COST[tool] + m.A_L * m.lamL)
    return m.fit_tilt(np.bincount(flisar, minlength=m.NT).astype(float), lb, m.K.astype(float), m.strata)

def gamma_jk(okter, tool, mu):
    """γ̂ med standardfeil frå jackknife over makarar (makaren er eininga, ikkje bandet)."""
    eig = np.array([i for i, _ in band(okter, tool, "prod")]); fl = np.array([b["flis"] for _, b in band(okter, tool, "prod")])
    g = gamma(fl, mu, tool); n = len(okter)
    utan = np.array([gamma(fl[eig != i], mu, tool) for i in range(n)])
    return g, np.sqrt((n - 1) / n * ((utan - utan.mean()) ** 2).sum())

def designeffekt(okter, tool):
    """1 + (m−1)·ICC for K i banda til koppen: kor mykje banda til same makar liknar kvarandre."""
    gr = [np.array([b["K"] for b in o["band"] if b["verktoy"] == tool and b["oppgave"] == "prod"], float) for o in okter]
    k, n = len(gr), np.mean([len(x) for x in gr]); alle = np.concatenate(gr)
    msb = sum(len(x) * (x.mean() - alle.mean()) ** 2 for x in gr) / (k - 1); msw = sum(((x - x.mean()) ** 2).sum() for x in gr) / (len(alle) - k)
    icc = (msb - msw) / (msb + (n - 1) * msw); return 1 + (n - 1) * max(icc, 0.0), icc

def smak(okter):
    d = np.array([(m.pref[p["sym"]] - m.pref[p["asym"]]) * (1 if p["val"] == "sym" else -1) for o in okter for p in o["par"] if p["val"]])
    b = 0.0
    for _ in range(50):                  # logistisk helling, éin parameter
        s = 1 / (1 + np.exp(-b * d)); hess = (d ** 2 * s * (1 - s)).sum()
        if hess < 1e-9: break
        b += ((1 - s) * d).sum() / hess
    return (d > 0).mean(), b, len(d)

def rapport(okter, ut=print):
    skriv = ut; ut = lambda t: skriv(re.sub(r"(\d)\.(\d)", r"\1,\2", t))
    n = len(okter); res = dict(makarar=n)
    ut(f"{n} økter. Fyrste verktøy: stempel i {sum(o['rekkje'][0] == 'stempel' for o in okter)}, sting i {sum(o['rekkje'][0] == 'sting' for o in okter)}.")
    a, b, npar = smak(okter); res["smak"] = dict(del_symmetrisk=a, helling=b)
    ut(f"Smak: det mest symmetriske bandet vart valt i {100 * a:.0f} % av {npar} par (helling {b:.2f} per dobling av symmetrien).")
    g = np.random.default_rng(1)
    for tool in TOOLS:
        kal = [x for _, x in band(okter, tool, "kal")]; prod = [x for _, x in band(okter, tool, "prod")]
        mu, p, pi = malt_grammatikk(okter, tool); mu = mu / mu.sum(); dekl = m.MU[tool]
        null = [m.K[g.choice(m.NT, len(kal), p=dekl)].mean() for _ in range(2000)]
        r = res[tool] = dict(n_kal=len(kal), n_prod=len(prod), K_kal=float(np.mean([x["K"] for x in kal])), K_prod=float(np.mean([x["K"] for x in prod])),
                             K_erklart=float((dekl * m.K).sum()), K_malt=float((mu * m.K).sum()), fyll=p)
        ut(f"\n{tool.upper()}  ({len(kal)} tilfeldige band, {len(prod)} band til koppen)")
        ut(f"  Grammatikk: K i dei tilfeldige banda {r['K_kal']:.2f}. Erklært {r['K_erklart']:.2f} (95 % av utval på {len(kal)}: {np.percentile(null, 2.5):.2f} til {np.percentile(null, 97.5):.2f}). Fyllsannsyn {p:.2f} (erklært 0,50).")
        if pi is not None: ut("  Stempel i bruk: " + ", ".join(f"{k} {100 * v:.0f} %" for k, v in zip(PROGID, pi)))
        ut(f"  Band til koppen: K {r['K_prod']:.2f}. Verktøyet åleine, målt grammatikk: {r['K_malt']:.2f}.")
        tr = np.array([x["trykk"] for x in prod], float); c = m.COST[tool][[x["flis"] for x in prod]]
        ut(f"  Motor: {tr.mean():.1f} trykk og {np.mean([x['ms'] for x in prod]) / 1000:.0f} s per band. Samsvar mellom logga trykk og erklært kostnad: r = {np.corrcoef(tr, c)[0, 1]:.2f}.")
        if n >= 2:
            de, icc = designeffekt(okter, tool); r["designeffekt"] = de; ut(f"  Designeffekt for K: {de:.2f} (ICC {icc:.3f}).")
        if n >= MIN_MAKARAR and len(prod) >= MIN_BAND:
            for namn, base in (("erklart", dekl), ("malt", mu)):
                gh, se = gamma_jk(okter, tool, base); r["gamma_" + namn] = (gh, se)
                ut(f"  γ̂ med {'erklært' if namn == 'erklart' else 'målt'} grammatikk: {gh:+.3f} (90 % {gh - 1.645 * se:+.3f} til {gh + 1.645 * se:+.3f}).")
        else:
            ut(f"  γ̂ er ikkje rekna ut: krev minst {MIN_MAKARAR} makarar og {MIN_BAND} band til koppen per verktøy.")
    ut(f"\nVerktøygap i K (sting minus stempel): {res['sting']['K_prod'] - res['stempel']['K_prod']:.2f}. Grammatikken åleine gjev {res['sting']['K_erklart'] - res['stempel']['K_erklart']:.2f}.")
    return res

if __name__ == "__main__":
    rapport(les(sys.argv[1:]))
