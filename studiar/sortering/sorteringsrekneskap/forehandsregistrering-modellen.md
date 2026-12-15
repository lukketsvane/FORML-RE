# Førehandsregistrering 5: éin rekneskap for alle storleikar

Registrert: 2026-12-11T05:58:48Z (UTC). Før koden for denne prøva er skriven, før nokon kryssvalidering er rekna, og før nokon køyr med 200 celler.

## Kvifor ei femte prøve når den fjerde var den siste betalaren
Prøve 4 batt meg til å ikkje leggje til fleire betalarar. Denne prøva legg ikkje til nokon. Ho prøver forma på rekneskapen, ikkje innhaldet. I prøve 1 til 4 vart kvar storleik kalibrert for seg, med kvadratledd, på 19 vilkår. Resten søkk med storleiken for båe blandingane (utval +1,90 ved 30 celler til −1,35 ved 120; innsetjing +0,51 til −1,05). Ein rest som følgjer storleiken, peikar på ein rekneskap som er feil forma over storleik, og det kan prøvast.

Prøve 1 til 4 står som rapporterte. Anomalien vert ikkje skriven om.

## Kva eg veit på førehand
Eg kjenner resta for Levin-blandingane ved 30, 50, 80 og 120 celler, og kandidatlista under er skriven med den kunnskapen. Difor tel berre 200 celler, som aldri er køyrd, som prøve.

## Mål
Same som prøve 4, uendra: E, L, Δτ, Δκ, Δμ. Same kode for køyra (sortledger4.js), same seed (20261205), 400 køyr per vilkår, same 19 kalibreringsvilkår.

## Kandidatar (endeleg liste)
Felles modell over storleikane 30, 50, 80 og 120 (76 kalibreringsvilkår), minste kvadrat på vilkårssnitt, ν = ln(N/50):
- F1: 1, L, Δτ, Δκ, Δμ, ν
- F2: F1 + L·ν, Δτ·ν, Δκ·ν, Δμ·ν
- F3: 1, L, L², Δτ, Δτ², Δκ, Δμ, ν (forma frå prøve 4 pluss storleik)
- F4: F3 + L·ν, Δτ·ν, Δκ·ν, Δμ·ν

## Val av modell, berre på kalibreringa
Kryssvalidering med éin storleik ute: tilpass på kalibreringsvilkåra ved tre storleikar, spå dei 19 ved den fjerde, gjer det for alle fire. Mål: RMSE over dei 76 spådomane. Lågaste RMSE vinn; ligg to innanfor 0,05 prosentpoeng, vinn den med færrast ledd. Den vinnande modellen vert tilpassa på alle 76 vilkåra og frosen (koeffisientane vert skrivne til fil og hasha) før 200 celler vert køyrd.

## Prøva: 200 celler
Køyr dei 19 kalibreringsvilkåra og dei to Levin-blandingane ved N = 200. Ingen kalibrering ved 200 går inn i modellen.

## Hypotese H5
Storleiksdraget i resten kjem frå forma på rekneskapen, ikkje frå algotypane. Den frosne modellen gjev ein rest ved 200 celler med 95 %-intervall (bootstrap 4000 trekk over køyr i alle vilkår, modellen tilpassa på nytt i kvart trekk) som dekkjer null for båe blandingane.

## Hypotesen fell dersom
1. minst eitt av dei to intervalla ved 200 celler utelukkar null, eller
2. den frosne modellen spår dei 19 kalibreringsvilkåra ved 200 celler med RMSE over 1,5 gonger kryssvaliderings-RMSE-en sin. Då ber ikkje modellen over storleik for kalibreringa heller, og prøva tel som fallen, ikkje som uavgjord.

## Rapporterast same kva
Resta til den frosne modellen ved 30, 50, 80 og 120 celler (merkte som sette storleikar), CV-RMSE for alle fire kandidatane, RMSE ved 200, og stigninga til resten mot ln N.

## Bindingar
- Ingen nye betalarar og ingen nye mål.
- Kandidatlista er endeleg; regelen vel, ikkje eg.
- Fell H5: ingen fleire rekneskapsmodellar for sorteringa. Anomalien står, og neste steg er ornamentprøva.
- Held H5: det syner berre at rekneskapen var feil forma over storleik. Før det vert hevda i ein artikkel, må same frosne modell spå ein ny storleik (300 celler) før han vert køyrd.
- Tidsstempel og sha256 er lokale. Ekstern forsegling (OSF eller Zenodo) står att.
