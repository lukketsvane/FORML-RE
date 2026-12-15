"""Omslag og rekneskap for Stolatlas II (plate H–M)."""
import json, textwrap, numpy as np
from scipy.stats import rankdata
from felles import *

z = np.load(UT / 'rom.npz', allow_pickle=True)
ids, U = z['ids'], z['U']
d = META.set_index('id').loc[ids].reset_index(); n = len(d); aar = d.aar.values.astype(float)

# ================= omslag =================
fig = plt.figure(figsize=SIDE)
fig.text(0.075, 0.95, 'Stolatlas II', fontsize=30, fontweight='bold', va='top')
fig.text(0.075, 0.895, f'Seks plater til og tre føreseiingar til, på {tal(n)} stolar frå Nasjonalmuseet og Victoria and Albert Museum',
         fontsize=10.5, style='italic', va='top')
fig.text(0.075, 0.872, 'FORMLÆRE · Oslo, desember 2026', fontsize=9, va='top')
P = np.c_[rankdata(U[:, 0]) / n, 1 - rankdata(U[:, 1]) / n]
W, H = 2800, 3300
L = lerret(W, H)
for i in np.argsort(aar):
    r = d.iloc[i]; m = snu(sil(r.id), r.cx)
    a = 0.12 + 0.88 * np.clip((aar[i] - 1550) / 450, 0, 1) ** 1.6
    lim(L, m, 60 + P[i, 0] * (W - 120), 60 + P[i, 1] * (H - 120), 66, anker='midt', alpha=a)
ax = fig.add_axes([0.075, 0.10, 0.85, 0.85 * SIDE[0] / SIDE[1] * H / W])
vis(ax, L); ax.axis('off')
fig.text(0.075, 0.085, 'Alle stolane i formkartet, dei eldste lysast og dei yngste svartast. Dei gamle ligg ytst; dei nye har flytta seg inn mot midten.',
         fontsize=8.5, style='italic', va='top')
fig.savefig(FIG / 'z2_omslag.pdf'); fig.savefig(FIG / 'z2_omslag.png', dpi=200); plt.close(fig)

# ================= rekneskap =================
R = {k: json.load(open(FIG / f'{k}_resultat.json')) for k in 'hijklm'}
fig = side('Stolatlas II', '')
overskrift(fig, 0.93, 'Rekneskapen', 'tre nye føreseiingar skrivne før måling, og tre illustrasjonar')
rader = [
    ('H', '1.413, 4.3', 'Slektstreet', 'I det minste utspente treet, rota i den eldste stolen: djupn og år samvarierer, $\\rho$ ≥ 0,30.',
     f'ρ = {nk(R["h"]["rho"])}; stokka {nk(R["h"]["null_975"])} (97,5 %)', 'slo feil'),
    ('I', '1.432', 'Det nærliggande moglege', 'Nye ruter i kartet grensar til det busette oftare enn med stokka år (+5 prosentpoeng).',
     f'{nk(100 * R["i"]["A"], 0)} % mot {nk(100 * R["i"]["null_median"], 0)} %; etterpå: {nk(R["i"]["nov_median"] / R["i"]["nn_median"])} mot {nk(R["i"]["nov_stokka_median"] / R["i"]["nn_median"])} steg', 'slo feil'),
    ('J', '4.3, 1.411', 'Forfedrane', 'Illustrasjon: kortaste veg bakover frå åtte kjende stolar.',
     f'median steg {nk(R["j"]["median_steg_i_nabosteg"])} nabosteg', 'vist'),
    ('K', '6.672', 'Eigenstolar', 'Illustrasjon: dei åtte mjukaste aksane i formrommet.',
     f'akse 1 {nk(100 * R["k"]["moduser"][0]["varians"], 0)} %; tida sterkast på akse 3, ρ = {nk(R["k"]["moduser"][2]["rho_aar"])}', 'vist'),
    ('L', '6.3', 'Designarane', 'Éin designar spreier seg mindre enn stilen: median forhold ≤ 0,85 og under 1 for ≥ 75 %.',
     f'median {nk(R["l"]["median_forhold"])}; {nk(100 * R["l"]["del_under_1"], 0)} % under 1', 'slo feil'),
    ('M', '1.222, 1.43', 'Stolane som ikkje finst', 'Illustrasjon: ni hol i kartet og det formrommet set inn.',
     f'{len(R["m"]["hol"])} hol', 'vist'),
]
y = 0.84
fig.text(0.075, y, 'plate', fontsize=8, style='italic'); fig.text(0.14, y, 'setning', fontsize=8, style='italic')
fig.text(0.26, y, 'føreseiing', fontsize=8, style='italic'); fig.text(0.64, y, 'utfall', fontsize=8, style='italic')
fig.add_artist(plt.Line2D([0.075, 0.925], [y - 0.008, y - 0.008], lw=0.5, color='k'))
y -= 0.03
for p, setn, tittel, fore, utf, dom in rader:
    fig.text(0.075, y, p, fontsize=10, fontweight='bold', va='top')
    fig.text(0.14, y, setn, fontsize=7.5, va='top', family=MONO)
    fig.text(0.26, y, tittel, fontsize=9, va='top', style='italic')
    fig.text(0.26, y - 0.019, '\n'.join(textwrap.wrap(fore, 50)), fontsize=8.5, va='top', linespacing=1.35)
    fig.text(0.64, y - 0.019, '\n'.join(textwrap.wrap(utf, 32)), fontsize=7, va='top', family=MONO, linespacing=1.5)
    fig.text(0.925, y, dom, fontsize=9, va='top', ha='right', fontweight='bold' if dom == 'slo feil' else 'normal')
    nl = max(len(textwrap.wrap(fore, 50)), len(textwrap.wrap(utf, 32)))
    y -= 0.03 + 0.0165 * nl + 0.012
    fig.add_artist(plt.Line2D([0.075, 0.925], [y + 0.012, y + 0.012], lw=0.3, color='k'))
brodtekst(fig, 0.075, y - 0.01,
    'Ingen av dei tre heldt. Med band I er det to av ni: svermen (C) og minnet (D). Begge er lokale. Kvar gong atlaset leitar etter ein '
    'struktur utover det lokale, finn det ingen: ikkje eitt slektstre (H), ingen målbar front i kartet (I), og handa til designaren held forma '
    'berre litt tettare enn stilen (L). Formhistoria ser ut som ein fletta sverm med kort minne, ikkje ein arkitektur.\n\n'
    'For læra tyder det at 1.413 og 4.3 held som utsegner om lokale steg, men ikkje som bilete av heile historia. 6.3 er ikkje motprova: '
    'designarane ligg tettare enn stilen i 3 av 4 tilfelle, men skilnaden er liten, og dei som flytta svermen, spreier seg mest.\n\n'
    'Atterhald. Same som i band I: silhuetten er eit museumsfoto, og synsvinkelen styrer mykje av formrommet (K, akse 1 og 4). '
    'Ingenting er forsegla; føreseiingane står i forehandsnotat.md, skrivne 05.37 UTC før målinga. Prøva i I hadde for grove ruter til å skilje; '
    'målet i I c vart lagt til etterpå.', breidd=104, size=8.5)
lagre(fig, 'z3_rekneskap')
