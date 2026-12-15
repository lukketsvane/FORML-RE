# Førehandsregistrering 3: lyskjegla som betalar

Registrert: 2026-12-05T04:53:57Z (UTC), etter at prøve 2 (tidsbetalaren) fall, og før koden for denne prøva er skriven.

## Utfall av prøve 2
H2 fall etter eigen regel: fire av seks intervall utelukka null. For boble + utval krympa resten til +1,3, +0,4 og −0,1 poeng ved 30, 50 og 80 celler. For boble + innsetjing stod det att ein positiv rest på +1,8, +2,5 og +1,3 poeng.

## Hypotese H3
Resten for innsetjing er betalt av kor mykje av rekkja cella må sjå før ho rører seg: lyskjegla. Ei boblecelle ser to naboar. Ei innsetjingscelle rører seg berre når heile venstresida er sortert, og ser difor i snitt halve rekkja.

## Mål
- Same E, L og Δτ som i prøve 2.
- Kjegle Δκ = |κ_A − κ_B|, der κ er kor mange celler regelen til typen avheng av før eit steg, delt på N, i snitt over køyret. Boble: 2/N. Utval: 1/N. Innsetjing: (i − 1)/N for ei celle på plass i, i snitt over cellene som prøver å røre seg. Port-boble med k: (k + 2)/N.

## Kalibreringsfamilie (ingen Levin-blandingar)
Boble (p = 1) mot port-boble: ei boblecelle som berre rører seg når dei k cellene til venstre for henne står i rekkje.
- k ∈ {0, N/8, N/4, N/2, N}, avrunda
- 5 vilkår, 400 køyr kvar, for N ∈ {30, 50, 80}. Seed 20261205.

## Modell
E = c0 + c1·L + c2·L² + c3·Δτ + c4·Δτ² + c5·Δκ. Familien frå prøve 2 og den nye familien vert kalibrerte saman (14 vilkår), for kvar N for seg.

## Spådom
For båe blandingane og alle tre N ligg 95 %-intervallet for resten rundt null.

## Hypotesen fell dersom
Minst eitt av dei seks intervalla utelukkar null.

## Bindingar
Ingen fleire betalarar etter at data er sett. Dersom H3 fell, vert resten rapportert som ein rest som står etter tre namngjevne betalarar.
