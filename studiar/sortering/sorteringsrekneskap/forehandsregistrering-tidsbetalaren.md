# Førehandsregistrering: tidsbetalaren

Registrert: 2026-12-05T04:52:13Z (UTC), før koden for prøva er skriven og før nokon data er sett.

## Bakgrunn
Fyrste prøve (sortledger.js) namngav éin betalar, mobilitet. Han forklarte om lag 73 % av klumpinga ved 50 celler, men resten skifta forteikn mellom 30 og 80 celler. Denne prøva namngjev éin betalar til, og ikkje fleire.

## Hypotese H2
Klumpinga av algotypar i Levin sine blandingar (boble + utval, boble + innsetjing) er betalt av to ting: kor mykje ei celle sjølv rører seg (mobilitet) og når i køyret ho rører seg (tidspunkt).

## Mål
- Klumping E: snitt over heile køyret av (aggregering − sjanse). Aggregering = del celler der båe naboane har same type. Sjanse = snitt over 200 stokkingar av typane.
- Mobilitet L = |ln(M_A / M_B)|, der M er sjølvinitiert forflytting per celle per steg i fyrste halvdel av køyret (som i fyrste prøve).
- Tidspunkt Δτ = |τ_A − τ_B|, der τ er tidstyngdepunktet til den sjølvinitierte forflyttinga for typen, som del av køyret (0 = start, 1 = slutt).

## Kalibreringsfamilie (ingen Levin-blandingar)
Boble (p = 1) mot boble med aktiveringssannsyn p og ein tidsport D: den andre typen rører seg ikkje før steg D.
- p ∈ {1, 0,5, 0,15}
- D ∈ {0, 0,5, 1,0} × T_b(N), der T_b(N) er snittleg sorteringstid for ei rein boblerekkje med N celler, målt i same skript over 200 køyr.
- 9 vilkår, 400 køyr kvar, for N ∈ {30, 50, 80}. Seed 20261205.

## Modell
E = c0 + c1·L + c2·L² + c3·Δτ + c4·Δτ², minste kvadrat på vilkårssnitta, for kvar N for seg.

## Spådom
For båe blandingane og alle tre N ligg 95 %-intervallet for resten (E_observert − E_spådd, bootstrap med 4000 trekk over køyr) rundt null.

## Hypotesen fell dersom
Minst eitt av dei seks intervalla utelukkar null. Då står det att ein rest etter to namngjevne betalarar, og han vert rapportert som han er.

## Bindingar
Ingen fleire betalarar vert lagde til etter at data er sett. Måla over vert ikkje endra. Koden vert lagd i same mappe som sortledger2.js.
