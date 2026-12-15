# Stolatlas

Tretten plater og ni føreseiingar på 2 048 stolar frå STOLAR (Nasjonalmuseet og V&A). 5. desember 2026.

- `stolatlas.pdf`: begge banda, 18 sider. Band I er side 1–10 (omslag, rekneskap, plate A–G), band II er side 11–18 (omslag, rekneskap, plate H–M). 165 × 239 mm, svartblekk, Crimson Pro.
- `figurar/i_fylling.gif`: formkartet fyller seg, 1500–2020. `figurar/j_morf.gif`: forfedrane morfar over i dei kjende stolane.
- `forehandsnotat.md`: føreseiingane B–G (band I) og H, I, L (band II), skrivne før måling. Ikkje forsegla.
- `figurar/`: kvar side som PDF og PNG (200 dpi). `c1_kart_stor.png` er silhuettkartet i stor oppløysing.
- `resultat/`: tala bak kvar plate (JSON).
- `kode/`: alt som skal til for å byggje atlaset på nytt.

## Utfall

| | påstand | føreseiing | utfall |
|---|---|---|---|
| A | 6.672 | setet varierer lite | vist (illustrasjon) |
| B | 6.6721 | kutt ved setet: under meir likt enn over | slo feil |
| C | 3.3 | stilen er ein sverm | held: 31 % mot 9 % |
| D | 4.3, 1.412 | landskapet hugsar | held: 27 mot 114 år, attlivingar |
| E | 4.2 | stillstand og sprang | slo feil: glidande |
| F | 2.201 | forma låg i røyret | slo feil: alt flytta seg kring 1925 |
| G | 2.2, 3.21 | beina følgjer materialet, ikkje storleiken | slo feil |

| H | 1.413, 4.3 | slektstreet: djupn frå eldste stol følgjer året | slo feil: ρ 0,06 |
| I | 1.432 | nye ruter i kartet grensar til det busette | slo feil: 85 % mot 85 % |
| J | 4.3, 1.411 | forfedrane til åtte kjende stolar | vist (illustrasjon) |
| K | 6.672 | eigenstolar, dei mjukaste aksane | vist (illustrasjon) |
| L | 6.3 | designaren spreier seg mindre enn stilen | slo så vidt feil: 0,89, krav 0,85 |
| M | 1.222, 1.43 | stolane som ikkje finst, hol i kartet | vist (illustrasjon) |

Mål som er lagde til etterpå, er merkte «lagt til etterpå» på platene.

## Køyre

Data: repoet lukketsvane/stolar-db (commit a353186). Python 3 med numpy, pandas, scipy, scikit-image, scikit-learn, umap-learn, matplotlib, pillow, pymupdf. Køyr frå `kode/`.

```
export STOLAR=/sti/til/stolar-db UT=/sti/til/ut FIG=$UT/fig FONTAR=/sti/til/crimson-pro
python s0_silhuett.py      # silhuettar -> sil/, sil.npz, meta.csv
python s1_kvalitet.py      # flagg K1–K4, årstal
python s2_rom.py           # formrom: PCA 40, UMAP, kNN -> rom.npz
python g_bein_hires.py     # beinbreidd frå fullt oppløyste foto
# band I
python a_held.py; python b_kutt.py; python c_sverm.py; python d_minne.py
python e_sprang.py; python f_royret.py; python g_veks.py
python s9_omslag.py        # omslag og rekneskap
# band II
python h_tre.py; python i_naer.py; python i_gif.py; python j_forfedrar.py; python j_gif.py
python k_eigen.py k_tekst.txt; python l_mal.py; python l_plate.py; python m_hol.py
python s10_band2.py        # omslag og rekneskap
```

Til slutt vart sidene slegne saman med pymupdf: band I z0, z1, a, b, c1, c2, d, e, f, g; band II z2, z3, h, i, j, k, l, m. Frø: 20261205.
