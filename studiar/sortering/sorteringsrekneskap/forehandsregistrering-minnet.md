# Førehandsregistrering 4: minnet som betalar

Registrert: 2026-12-05T05:29:21Z (UTC), etter at prøve 3 (lyskjegla) fall på boble + utval, og før koden for denne prøva er skriven. Minnet vart namngjeve offentleg som neste betalar i bloggposten «Kven betaler for at tala klumpar seg?» før denne registreringa.

## Utfall av prøve 3
H3 fall etter eigen regel. Boble + innsetjing gjekk opp (+0,1, −0,4, −0,5 poeng ved 30, 50, 80 celler). For boble + utval stod det att +1,1 [0,4, 1,8], +0,7 [0,1, 1,3] og +0,05 [−0,5, 0,6] poeng.

## Hypotese H4
Resten for utval er betalt av minnet: utvalcella ber ein peikar (ideal) mellom stega og handlar på det ho såg før, ikkje berre på det ho ser no. Boble- og innsetjingsceller ber ingen tilstand mellom stega.

## Mål
- Same E, L, Δτ og Δκ som i prøve 3.
- Minnelast μ for ein type = snittet over forsøka hans av talet på celler som avgjer handlinga utan å vere sette i dette steget, delt på N.
  - Boble, innsetjing, port-boble: μ = 0.
  - Utval: μ = min(ideal, i)/N, der i er plassen til cella (posisjonane framfor peikaren reknar ho som ferdige).
  - Minne-port-boble med k (ny, sjå under): μ = min(k, i)/N i forsøk der ho handlar på eit lagra flagg, elles 0.
- Δμ = |μ_A − μ_B|, i snitt over køyret.

## Kalibreringsfamiliar (ingen Levin-blandingar)
1. Boble (p = 1) mot boble (p, D), p ∈ {1, 0,5, 0,15}, D ∈ {0, 0,5, 1}·T_b(N) (som prøve 2).
2. Boble mot port-boble, k ∈ {0, N/8, N/4, N/2, N} (som prøve 3).
3. Ny: boble mot minne-port-boble, k ∈ {0, N/8, N/4, N/2, N}. Cella sjekkar dei k cellene til venstre. Står dei i rekkje, lagrar ho eit flagg og oppfører seg deretter som ei vanleg boblecelle resten av køyret utan å sjekke att. Står dei ikkje i rekkje, ventar ho og sjekkar på nytt neste gong. Kjegla er (min(k, i) + 2)/N når ho sjekkar og 2/N når ho brukar flagget.
- 19 vilkår, 400 køyr kvar. Seed 20261205.

## Storleikar
N ∈ {30, 50, 80} som før, og N = 120, som aldri er køyrd. Kvar N vert kalibrert for seg.

## Modell
E = c0 + c1·L + c2·L² + c3·Δτ + c4·Δτ² + c5·Δκ + c6·Δμ, minste kvadrat på vilkårssnitt. Rest med bootstrap (4000 trekk) over køyr, både i kalibrering og blanding.

## Spådom
For båe blandingane og alle fire N ligg 95 %-intervallet for resten rundt null.

## Hypotesen fell dersom
Minst eitt av dei åtte intervalla utelukkar null. Regelen er streng: med åtte intervall fell ein sann hypotese om lag ein gong av tre. Han er halden uendra frå prøve 2 og 3 så prøvene kan samanliknast, og alle åtte intervalla vert rapporterte same kva.

## Bindingar
- Ingen fleire betalarar etter at data er sett.
- Dette er den siste betalaren for sorteringa. Fell H4, står resten som ein rest etter fire namngjevne betalarar. Han vert rapportert som ei uløyst anomali for formlæra og ikkje forklart bort.
- Måla i prøve 1 til 3 vert ikkje endra.
