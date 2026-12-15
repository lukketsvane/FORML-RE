"""N4: kontrollar for dobbel kontur. (1) same hender, same år, same medium: Broström og Ihrestam 1992 i Bohuslän og Östergötland.
(2) dobbel kontur målt berre i skrogbandet (under mannskapsstrekane). (3) kontaktark for augekontroll.
(4) samsvar mellom to registratorar om skrogtypen. (5) strekbreidd i høve til skipslengda."""
import sys, json, io, contextlib; sys.path.insert(0, '/home/claude/utf')
with contextlib.redirect_stdout(io.StringIO()):
    import n3_kontur as K3
from felles import *
META = K3.META; BI = K3.BI
YR = np.array([META[s].get('year') if s in META else None for s in K3.src], dtype=object)
DT = np.array([META[s].get('documentation_type_en') if s in META else None for s in K3.src], dtype=object)
R = {}
def skriv(nm, k):
    if k.sum() < 4: print(nm, 'for få', k.sum()); return
    g = K3.del_ki(k, K3.DK.astype(float)); R[nm] = g; print(f"{nm:50s} {100 * g['v']:4.0f} % ({100 * g['ki'][0]:.0f}–{100 * g['ki'][1]:.0f}) n {g['n']} berg {g['berg']}")
bi = K3.AU == BI; pl = DT == 'Tracing (Plastic)'
for L in ('Bohuslän', 'Mälardalen', 'Östergötland'):
    for nm, k in ((f'{L}, plast, 1991–1992', (YR == 1991) | (YR == 1992)), (f'{L}, plast, 1996–1999', np.isin(YR, [1996, 1997, 1998, 1999])), (f'{L}, plast, 2004–2018', np.isin(YR, list(range(2004, 2019))))):
        skriv('B&I ' + nm, bi & pl & (K3.LS == L) & k)
# (2) skrogbandet: berre rader frå kjøllina og 0,14 skipslengder opp (mannskapsstrekar står over)
def skrogband(x, gap=3, h=0.14):
    ink = x > 0.5; W = x.shape[1]; cols = np.nonzero(ink.any(0))[0]; L = cols.max() - cols.min() + 1
    top = int(72 - h * L); c = np.arange(cols.min() + int(0.3 * L), cols.min() + int(0.7 * L)); n = t = 0
    for j in c:
        r = np.nonzero(ink[max(top, 0):76, j])[0]
        if r.size == 0: continue
        t += 1; n += (np.diff(r) > gap).any()
    return n / max(t, 1)
D2 = np.array([skrogband(x) for x in K3.X]); DK2 = D2 > 0.5
print('samsvar heil kolonne mot skrogband:', f'{100 * np.mean(DK2 == K3.DK):.0f} %')
R['skrogband'] = {}
for L in ('Bohuslän', 'Mälardalen', 'Östergötland'):
    for nm, k in ((f'alle, {L}', K3.LS == L), (f'Broström og Ihrestam, {L}', bi & (K3.LS == L))):
        g = K3.del_ki(k, DK2.astype(float)); R['skrogband'][nm] = g; print(f"skrogband {nm:38s} {100 * g['v']:4.0f} % ({100 * g['ki'][0]:.0f}–{100 * g['ki'][1]:.0f})")
# (3) kontaktark: 30 tilfeldige skip per gruppe, sortert etter D
rng = np.random.default_rng(SEED + 4)
fig = plt.figure(figsize=(12, 13))
for gi, (nm, k) in enumerate((('B&I Bohuslän, dobbel', bi & (K3.LS == 'Bohuslän') & K3.DK), ('B&I Mälardalen+Östergötland, dobbel', bi & np.isin(K3.LS, ['Mälardalen', 'Östergötland']) & K3.DK),
                              ('B&I Bohuslän, enkel', bi & (K3.LS == 'Bohuslän') & ~K3.DK), ('B&I Mälardalen+Östergötland, enkel', bi & np.isin(K3.LS, ['Mälardalen', 'Östergötland']) & ~K3.DK))):
    ix = rng.choice(np.nonzero(k)[0], 30, replace=False)
    for q, i in enumerate(ix):
        ax = fig.add_axes([0.01 + (q % 6) * 0.165, 0.97 - gi * 0.245 - (q // 6 + 1) * 0.044, 0.16, 0.042]); ax.imshow(K3.X[i][30:80], cmap='gray_r', vmin=0, vmax=1, interpolation='nearest'); ax.axis('off')
        ax.text(0, 0, f'{i}', fontsize=6, va='top')
    fig.text(0.01, 0.975 - gi * 0.245, nm, fontsize=11)
fig.savefig('/tmp/n4_kontakt.png', dpi=90)
# (4) samsvar mellom to registratorar om skroget har dobbel kontur (same skip, to teikningar)
with contextlib.redirect_stdout(io.StringIO()):
    import k1_korrelogram as k
def kj(s): return SCENES[s]['source_id']
def forf(s): m = META.get(kj(s)); return (m.get('author') or m.get('creator')) if m else None
def skip(r): return k.SK(r['a']) + k.SK(r['b']) >= 1 and k.UK(r['a']) and k.UK(r['b'])
def samsvar(slag, krav):
    o = [r for r in k.rows if r['slag'] in slag and r['a'] in k.Xr and r['b'] in k.Xr and krav(r)]
    a = np.array([K3.dobbel(k.Xr[r['a']].astype(np.float32)) > 0.5 for r in o]); b = np.array([K3.dobbel(k.Xr[r['b']].astype(np.float32)) > 0.5 for r in o])
    po = float(np.mean(a == b)); pa, pb = a.mean(), b.mean(); pe = pa * pb + (1 - pa) * (1 - pb); kap = (po - pe) / (1 - pe)
    return dict(n=len(o), samsvar=po, kappa=float(kap), del_a=float(pa), del_b=float(pb))
R['samsvar'] = {'ulike personar': samsvar(('uavhengig', 'uklar', 'same teikning'), lambda r: skip(r) and forf(r['sa']) and forf(r['sb']) and forf(r['sa']) != forf(r['sb'])),
                'uavhengig+uklar': samsvar(('uavhengig', 'uklar'), skip), 'uavhengig': samsvar(('uavhengig',), skip)}
for nm, v in R['samsvar'].items(): print(f"samsvar {nm:16s} n {v['n']:3d} samsvar {100 * v['samsvar']:.0f} % kappa {v['kappa']:.2f} delar {100 * v['del_a']:.0f}/{100 * v['del_b']:.0f} %")
# (5) strekbreidd: 2 × medianen av avstandstransformen på ryggen av blekket, i pikslar av 160 (skipslengda)
def strek(x):
    ink = (x > 0.5).astype(np.uint8); dt = cv2.distanceTransform(ink, cv2.DIST_L2, 5); rygg = (dt > 0) & (dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)))
    return 2 * np.median(dt[rygg]) if rygg.any() else np.nan
W = np.array([strek(x) for x in K3.X]); R['strek'] = {L: K3.del_ki(bi & (K3.LS == L), W) for L in ('Bohuslän', 'Mälardalen', 'Östergötland')}
for L, g in R['strek'].items(): print(f"strekbreidd B&I {L:12s} {g['v']:.2f} px av 160 ({g['ki'][0]:.2f}–{g['ki'][1]:.2f})")
json.dump(R, open(UT / 'n4_resultat.json', 'w'), indent=1, ensure_ascii=False)
