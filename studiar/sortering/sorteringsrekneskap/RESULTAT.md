# Sorteringsrekneskapen: fire prøver (2026-12-05)

Rest = observert klumping minus det dei namngjevne betalarane står for, i prosentpoeng, med 95 %-intervall (bootstrap, 4000 trekk). 400 køyr per vilkår. Seed 20261205.

| Prøve | Betalarar | Boble + utval, N = 30 / 50 / 80 | Boble + innsetjing, N = 30 / 50 / 80 |
|---|---|---|---|
| 1 | rørsle | +2,70 [1,95, 3,46] / +1,28 [0,64, 1,89] / −2,36 [−3,30, −1,45] | +0,73 [−0,47, 1,88] / +1,93 [1,13, 2,70] / +2,90 [2,30, 3,51] |
| 2 | + tidspunkt | +1,28 [0,60, 2,00] / +0,37 [−0,20, 0,95] / −0,14 [−0,69, 0,39] | +1,76 [0,86, 2,63] / +2,46 [1,71, 3,19] / +1,31 [0,69, 1,91] |
| 3 | + lyskjegle | +1,07 [0,39, 1,77] / +0,68 [0,07, 1,29] / +0,05 [−0,51, 0,60] | +0,11 [−0,83, 1,07] / −0,37 [−1,16, 0,37] / −0,48 [−1,20, 0,21] |
| 4 | + minne | +1,90 [0,91, 2,90] / +0,09 [−0,86, 1,06] / −0,07 [−0,92, 0,76] | +0,51 [−0,42, 1,45] / −0,68 [−1,49, 0,12] / −0,78 [−1,49, −0,08] |
| 4 | + minne, N = 120 (ny storleik) | −1,35 [−2,10, −0,53] | −1,05 [−1,68, −0,42] |

- Prøve 1: målet for rørsle vart revidert to gonger på kalibreringsfamilien før det endelege køyret (sjå bloggposten). Ikkje førehandsregistrert.
- Prøve 2: førehandsregistrert 2026-12-05T04:52:13Z (`forehandsregistrering-tidsbetalaren.md`). H2 fall.
- Prøve 3: førehandsregistrert 2026-12-05T04:53:57Z (`forehandsregistrering-lyskjegla.md`). H3 fall på boble + utval ved N = 30 og 50.
- Prøve 4: førehandsregistrert 2026-12-05T05:29:21Z (`forehandsregistrering-minnet.md`, sha256 i `hashlogg.txt`), køyrd 05:30–05:31Z. H4 fall: fire av åtte intervall utelukkar null. Minnelasta til utval (0,29–0,32) låg over det kalibreringsfamilien nådde (0,21–0,25), så spådomen ekstrapolerte. Etter bindinga var dette siste betalar: resten står som ei uløyst anomali. Han søkk med N og går under null ved 120 celler for båe blandingane.

## Prøve 5: éin rekneskap for alle storleikar (2026-12-11)

Førehandsregistrert 05:58:48Z (`forehandsregistrering-modellen.md`, sha256 i `hashlogg.txt`). Ingen nye betalarar eller mål. Felles modell over 30–120 celler, vald ved kryssvalidering med éin storleik ute på kalibreringsvilkåra åleine (CV-RMSE i poeng: F1 1,09, F2 0,94, F3 0,83, F4 0,80; regelen valde F3, sidan han ligg innanfor 0,05 av den beste og har færre ledd). Frosen 06:00:00Z (`frosen5.json`, hasha) før 200 celler vart køyrd. Køyra for 30–120 er dei same som i prøve 4, kontrollert til siste siffer.

| N | Boble + utval | Boble + innsetjing |
|---|---|---|
| 30 (sett) | +1,75 [1,08, 2,43] | +0,62 [−0,16, 1,44] |
| 50 (sett) | +0,75 [0,17, 1,36] | +0,25 [−0,42, 0,96] |
| 80 (sett) | +0,49 [−0,05, 1,06] | −0,24 [−0,83, 0,34] |
| 120 (sett) | −0,35 [−0,90, 0,22] | −0,83 [−1,28, −0,35] |
| **200 (prøva)** | **−1,51 [−2,08, −0,93]** | **−1,40 [−1,82, −0,98]** |
| stigning mot ln N | −1,63 [−1,99, −1,26] | −1,10 [−1,52, −0,67] |

- Kalibreringa ved 200 celler: RMSE 1,11 poeng, under grensa 1,24 (1,5 × CV-RMSE). Modellen ber over storleik for kalibreringa.
- H5 fall: båe intervalla ved 200 celler utelukkar null. For innsetjing ligg L, Δτ, Δκ og Δμ kvar for seg innanfor spennet til kalibreringa ved 200, så feilen kjem ikkje av ekstrapolering i eitt mål. For utval ligg Δμ (0,32) over spennet (0,26).
- Bindinga gjeld: ingen fleire rekneskapsmodellar for sorteringa. Anomalien står, no skarpare: Levin-blandingane klumpar seg om lag 1,1 poeng (utval) og 0,8 poeng (innsetjing) mindre enn betalarane spår for kvar dobling av rekkja. Neste steg er ornamentprøva.
- Filer: `sortledger5.js` (same køyr, kvart køyr lagra) → `koyr5_N.json`; `modell5.py` → `frosen5.json`; `rest5.py` → `rest5.json`.

Filer: `sortledger.js` + `ledgerfit.js` → `sortledger_N.json`, `ledgerfit_N.json`; `sortledger2.js` → `tid_N.json`; `sortledger3.js` → `kjegle_N.json`; `sortledger4.js` → `minne_N.json` (+ `.log`). Køyr med `node sortledger4.js 50 400` (N, så tal køyr).
