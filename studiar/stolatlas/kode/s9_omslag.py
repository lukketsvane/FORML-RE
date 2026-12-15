"""Omslag (ein stol for kvart år) og rekneskapssida for stolatlaset."""
import json, numpy as np
from felles import *

d = META[META.ok].copy()
d = d[(d.aar >= 1540) & (d.aar < 2020)]
rng = np.random.default_rng(SEED)

# ================= omslag =================
fig = plt.figure(figsize=SIDE)
fig.text(0.075, 0.95, 'Stolatlas', fontsize=30, fontweight='bold', va='top')
fig.text(0.075, 0.895, 'Sju plater og seks føreseiingar på 2 048 stolar frå Nasjonalmuseet og Victoria and Albert Museum',
         fontsize=10.5, style='italic', va='top')
fig.text(0.075, 0.872, 'FORMLÆRE · Oslo, desember 2026', fontsize=9, va='top')
COLS, A0 = 20, 1540
ROWS = (2020 - A0) // COLS
CP = 72
L = lerret(COLS * CP, ROWS * CP)
brukt = 0
for k in range(ROWS * COLS):
    y = A0 + k
    c = d[np.abs(d.aar - y) < 0.5]
    if len(c) == 0:
        continue
    r = c.iloc[rng.integers(len(c))]
    m = snu(sil(r.id), r.cx); s = 0.84 * CP / max(m.shape)
    row, col = divmod(k, COLS)
    lim(L, m, col * CP + CP / 2, row * CP + CP - 3, m.shape[0] * s)
    brukt += 1
hh = 0.85 * SIDE[0] / SIDE[1] * ROWS / COLS
ax = fig.add_axes([0.075, 0.83 - hh, 0.85, hh])
vis(ax, L, extent=[0, COLS, ROWS, 0]); ax.set_xlim(0, COLS); ax.set_ylim(ROWS, 0)
ax.set_xticks([]); ax.set_yticks(np.arange(ROWS) + 0.5); ax.set_yticklabels([f'{A0 + i * COLS}' for i in range(ROWS)], fontsize=6.5, family=MONO)
for sp in ax.spines.values(): sp.set_visible(False)
ax.tick_params(length=0)
fig.text(0.075, 0.83 - hh - 0.015, f'Ein stol for kvart år frå {A0} til 2019, der samlingane har ein ({brukt} av {ROWS * COLS} år). Tomme ruter er år utan stol.\n'
         'Før 1850 er dei fleste dateringane runde tiår eller halve hundreår; difor står dei eldste stolane i kolonnar.',
         fontsize=8.5, style='italic', va='top')
fig.savefig(FIG / 'z0_omslag.pdf'); fig.savefig(FIG / 'z0_omslag.png', dpi=200); plt.close(fig)

# ================= rekneskap =================
R = {k: json.load(open(FIG / f'{k}_resultat.json')) for k in 'abcdefg'}
fig = side('Stolatlas', '')
overskrift(fig, 0.93, 'Rekneskapen', 'seks føreseiingar skrivne før måling, og kva som skjedde')
rader = [
    ('A', '6.672', 'Kva stolen held fast', 'Kjend frå før (forsegla prøve 12.11.2026); her vist med ekte silhuettar.',
     f'setet {nk(R["a"]["spreiing_sete"])}, toppen {nk(R["a"]["spreiing_topp"])}; stiging {nk(R["a"]["stiging"])}', 'vist'),
    ('B', '6.6721', 'Kutt ved setet', 'Over setet spriker forma meir enn under (1 − IoU).',
     f'under {nk(R["b"]["avstand_understell"])}, over {nk(R["b"]["avstand_rygg"])}; omhylling {nk(R["b"]["avstand_understell_omhyll"])} / {nk(R["b"]["avstand_rygg_omhyll"])}', 'slo feil'),
    ('C', '3.3', 'Svermen', 'Same stil blant 10 nærmaste: over tilfeldig, under 0,5; stilar nær i tid overlappar meir.',
     f'{nk(R["c"]["reinleik"])} mot {nk(R["c"]["tilfeldig"])}; ρ = {nk(R["c"]["rho_lyft_tid"])}', 'held'),
    ('D', '4.3, 1.412', 'Minnet', 'Nærmaste formnabo nærare i tid enn tilfeldig; lange gap endar i attkomststilar.',
     f'{R["d"]["median_gap"]:.0f} mot {R["d"]["median_gap_tilfeldig"]:.0f} år; {nk(100 * R["d"]["attkomst_obs"], 0)} % mot {nk(100 * R["d"]["attkomst_venta"], 0)} %', 'held'),
    ('E', '4.2', 'Stillstand og sprang', 'Dei tre største stega ber over 40 % av vegen, og minst eitt er over støy.',
     f'{nk(100 * R["e"]["topp3_del"], 0)} %; {len(R["e"]["over_stoy"])} av {len(R["e"]["steg"])} over støy', 'slo feil'),
    ('F', '2.201', 'Stolen i røyret', 'Metall og kryssfiner kjem før forma skil seg frå trestolane same tid; etterslep ≥ 20 år for stål.',
     f'metall over linja {nk(100 * R["f"]["metall"]["del_over_etter_1925"], 0)} %, tre {nk(100 * R["f"]["tre_over_terskel"], 0)} %', 'slo feil'),
    ('G', '2.2, 3.21', 'Når stolen veks', 'Stiging log(beintjukkleik) mot log(høgd) under 0,5.',
     f'{nk(R["g"]["stiging"])}; innan 50 år {nk(R["g"]["stiging_innan"])}', 'slo feil'),
]
y = 0.84
fig.text(0.075, y, 'plate', fontsize=8, style='italic'); fig.text(0.14, y, 'setning', fontsize=8, style='italic')
fig.text(0.26, y, 'føreseiing', fontsize=8, style='italic'); fig.text(0.64, y, 'utfall', fontsize=8, style='italic')
fig.text(0.925, y, '', fontsize=8, ha='right')
fig.add_artist(plt.Line2D([0.075, 0.925], [y - 0.008, y - 0.008], lw=0.5, color='k'))
y -= 0.03
import textwrap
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
fig.text(0.075, y - 0.01,
         'To av seks heldt. Det som held, er det læra seier om svermar og minne: stilane er synlege i omrisset\n'
         'utan å vere øyar, og forma er lokal i tid med lange bogar attende når historismen hentar fram eldre stolar.\n\n'
         'Det som slo feil, har ein felles kjerne. Kroppen held eitt mål, setehøgda, og rommet under setet. Han held\n'
         'ikkje ein halvdel av stolen (B) eller tjukkleiken på beinet (G), og forma flyttar seg ikkje i sprang (E) eller\n'
         'med materialet åleine (F). 6.6721 må lesast om aksar, ikkje om delar, og 2.201 bør skrivast om: røyret\n'
         'opna regionen, men flyttinga kring 1925 galdt tre òg.\n\n'
         'Atterhald. Silhuetten er eit museumsfoto, ikkje stolen: synsvinkel, beskjering og fotopraksis per museum\n'
         'går inn i alle måla. Stilreinleiken i C held innan same museum og synsvinkel (32 %). Ingenting her er\n'
         'forsegla; notatet med føreseiingane vart skrive før målinga (forehandsnotat.md). Omhyllinga i B, tida\n'
         'teken ut i G og dei gamle trestolane i F vart lagde til etter at føreseiinga slo feil, og er merkte slik.',
         fontsize=8.5, va='top', linespacing=1.45)
lagre(fig, 'z1_rekneskap')
