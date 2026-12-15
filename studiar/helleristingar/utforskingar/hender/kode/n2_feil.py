"""N2: registratorfeilen for namngjevne par. Same røyrleidning som K1 (k1_korrelogram.feil), men para er gruppert etter
forfattar og år frå SHFA-katalogen: ulike registratorar, same registrator i eit anna år, same registrator same år, same teikning.
Og: veks usemja med åra mellom dei to teikningane?"""
import sys, json, io, contextlib, pickle; sys.path.insert(0, '/home/claude/utf')
with contextlib.redirect_stdout(io.StringIO()):
    import k1_korrelogram as k
from felles import *
from s2_par import raa
META = json.load(open(CACHE / 'shfa_meta.json'))
def kj(s): return SCENES[s]['source_id']
def forf(s): m = META.get(kj(s)); return (m.get('author') or m.get('creator')) if m else None
def aar(s): m = META.get(kj(s)); return m.get('year') if m else None
def skip(r): return k.SK(r['a']) + k.SK(r['b']) >= 1 and k.UK(r['a']) and k.UK(r['b'])
ALLE = ('uavhengig', 'uklar', 'same teikning')
GRUPPER = {
 'ulike registratorar': lambda r: forf(r['sa']) and forf(r['sb']) and forf(r['sa']) != forf(r['sb']),
 'same registrator, anna år': lambda r: forf(r['sa']) and forf(r['sa']) == forf(r['sb']) and aar(r['sa']) and aar(r['sb']) and aar(r['sa']) != aar(r['sb']),
 'same registrator, same år': lambda r: r['slag'] != 'same teikning' and forf(r['sa']) and forf(r['sa']) == forf(r['sb']) and aar(r['sa']) and aar(r['sa']) == aar(r['sb']),
 'same teikning': lambda r: r['slag'] == 'same teikning' and forf(r['sa']) is not None,
}
R = {'grupper': {}}
for nm, g in GRUPPER.items():
    f = k.feil(ALLE, lambda r, g=g: skip(r) and g(r))
    if f is None: print(nm, 'for få par'); continue
    for m in k.MAAL: f[m].pop('boot_feil'); f[m].pop('boot_stil')
    R['grupper'][nm] = f
    print(f'{nm}: par {f["n"]}, berg {f["berg"]}, arkpar {f["arkpar"]} | ' + ' | '.join(f'{m} {f[m]["feil"]:.2f} ({f[m]["feil_ki"][0]:.2f}–{f[m]["feil_ki"][1]:.2f})' for m in ('profil', 'stamnreising', 'silhuett')))
# usemje mot år mellom teikningane, ulike registratorar
o = [r for r in k.rows if r['slag'] in ALLE and r['a'] in k.Xr and r['b'] in k.Xr and skip(r) and GRUPPER['ulike registratorar'](r) and aar(r['sa']) and aar(r['sb'])]
gap = np.array([abs(aar(r['sa']) - aar(r['sb'])) for r in o]); bg = np.array([raa(site[r['a']]) or site[r['a']] for r in o])
R['aar'] = {'n': len(o), 'berg': int(np.unique(bg).size), 'gap': gap.tolist()}
for m, zi in zip(k.MAAL, range(4)):
    if m == 'kjolboge': continue
    A = np.array([k.trekk(k.Xr[r['a']])[zi] for r in o], float); B = np.array([k.trekk(k.Xr[r['b']])[zi] for r in o], float)
    A = np.where(np.isfinite(A), A, k.MU[zi]); B = np.where(np.isfinite(B), B, k.MU[zi]); e = ((A - B) ** 2).sum(1) / 2 / k.VAR[zi]
    kort, lang = gap < 25, gap >= 25; ub = np.unique(bg); rng = np.random.default_rng(SEED + 995); bs = []
    ix = {b: np.nonzero(bg == b)[0] for b in ub}
    for _ in range(2000):
        q = np.concatenate([ix[b] for b in rng.choice(ub, ub.size)]); kk, ll = kort[q], lang[q]
        if kk.any() and ll.any(): bs.append(e[q][ll].mean() - e[q][kk].mean())
    R['aar'][m] = dict(e=e.tolist(), kort=float(e[kort].mean()), lang=float(e[lang].mean()), n_kort=int(kort.sum()), n_lang=int(lang.sum()), skilnad_ki=np.percentile(bs, [2.5, 97.5]).tolist(),
                       r_spearman=float(np.corrcoef(np.argsort(np.argsort(gap)), np.argsort(np.argsort(e)))[0, 1]))
    a_ = R['aar'][m]; print(f"{m}: under 25 år {a_['kort']:.2f} (n {a_['n_kort']}), 25 år eller meir {a_['lang']:.2f} (n {a_['n_lang']}), skilnad KI {np.round(a_['skilnad_ki'], 2)}, rangkorrelasjon {a_['r_spearman']:+.2f}")
print('år mellom teikningane: median', np.median(gap), 'spenn', gap.min(), gap.max(), 'berg', R['aar']['berg'])
json.dump(R, open(UT / 'n2_resultat.json', 'w'), indent=1, ensure_ascii=False)
