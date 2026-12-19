# Bandverkstaden

Fyrste utgåve (0.1, 14. desember 2026) av instrumentet for ornamentprøva i «Who pays for form?», kapittel 7.
Opne [index.html](index.html) lokalt i ein nettlesar. [Artikkelen](../../tekstar/who-pays-for-form/who-pays-for-form.pdf) forklarer kvifor reiskapen vert bytt.

Instrumentet avgjer ingenting. Det spør berre om det står att ein rest i banda når verktøyet og smaken til makaren er trekte frå. Éi økt gjev 16 band. Den registrerte prøva krev om lag 8 000 per verktøy.

## Gangen i ei økt

1. Makaren vel mellom to band, tolv gonger. Banda i eit par har like mange fylte ruter. Det eine har symmetri, det andre har ingen.
2. Makaren får eitt verktøy. Rekkjefølgja vert trekt tilfeldig. Fyrst seks band med tilfeldige merke, så åtte band til kanten på ein kopp.
3. Verktøybyte, og det same ein gong til.
4. Makaren ser rekneskapen sin og kan ta økta med seg som JSON.

Eit band er ei flis på 3 × 4 ruter som gjentek seg. Det er same verda som i artikkelen: 4 096 fliser, 16 symmetriar, K frå 2 til 12.

- **Sting.** Eitt trykk fyller eller tømmer éi rute.
- **Stempel.** Verktøyet deler ut eitt av åtte stempel til kvart band. Eitt trykk fyller eller tømmer alle rutene i same bane. Makaren kan be om eit nytt stempel, og då vert bandet tømt.

## Kva som vert målt, og kva som manglar

| Betalar i protokollen (7.2) | I denne utgåva |
|---|---|
| Grammatikk: kalibrering med tilfeldige merke | Seks band per verktøy, frå same person som lagar banda til koppen. Protokollen vil helst ha kalibreringa frå andre folk. |
| Motorkostnad: logga handlingar og tid | Kvart trykk med tid i millisekund. |
| Landskap: uavhengig panel | Manglar. |
| Smak: parval før produksjonen | Tolv par. |
| Mal: førre form i kjeda | Makaren ser sine eigne tidlegare band. Kjeder mellom makarar manglar. |
| Omhug: variert med instruks | Manglar. Det finst berre éin instruks. |
| Positiv kontroll: løynd helling i framlegga | Manglar. |
| Verktøybyte mellom økter | Byte midt i éi økt. |

## Førebelse val

Desse er mine val og bør avgjerast av iver før instrumentet vert prøvd på folk.

- Oppdraget («band til kanten på ein kopp»), 6 + 8 band per verktøy og 12 par.
- Stempelet vert delt ut, og makaren kan byte. Byte i produksjonen kan uttrykkje smak for éin type symmetri. Strata i analysen fangar berre kor mykje symmetri eit band har, ikkje kva slag. Det kan gje ein rest i stempelet åleine. Regelen om to verktøy hindrar at ein slik rest vert lesen som innstiging, men det bør avgjerast om byteknappen skal bort når makaren lagar band til koppen.
- Banda byrjar tomme. Verktøyet kjem ikkje med framlegg, så den løynde hellinga i den positive kontrollen har ingen stad å liggje enno.
- Dataa vert verande i nettlesaren til makaren. Felles innsamling krev ein samtykketekst og ei avgjerd om kvar dataa skal liggje.

## Filer

- `index.html`: sida. Kjernen mellom `/*KJERNE` og `/*SLUTT KJERNE*/` er fliseverda, omsett frå `experiments/tw.py` i kjeldepakka til artikkelen.
- `modell.py`: same modell i Python, kopiert frå `tw.py` og `ledger.py`.
- `sjekk_kjerne.js`: les kjernen ut av sida, slik at K, preferanse og stempelbaner kan samanliknast med `modell.py`. Dei er like for alle 4 096 fliser.
- `robot.js`: ein robot går gjennom ei heil økt på telefonskjerm med Playwright, tek skjermbilete (`skjerm/`) og lagrar økta (`okter/`). Roboten lastar òg sida på nytt midt i økta og sjekkar at steget står.
- `simuler.py`: simulerte makarar som skriv økter i same format. `python3 simuler.py <mappe> <makarar> [gamma] [fyllsannsyn] [sd_smak]`
- `analyse.py`: `python3 analyse.py okter/*.json`
- `sjekk.py` og `sjekk.txt`: etterprøving av analysen. Køyringa tek om lag seks minutt og gjev same tal kvar gong.

## Dataformat

Éi økt er eitt JSON-objekt.

- `id`: åtte tilfeldige hex-teikn. `start`: tidspunkt. `rekkje`: verktøya i den rekkjefølgja makaren fekk dei.
- `par`: tolv val. `sym` og `asym` er flisene, `symFyrst` seier kva som stod øvst, `val` er valet og `ms` er tida.
- `band`: 28 band. `verktoy` (stempel eller sting), `oppgave` (kal eller prod), `stempel` (namnet på stempelet bandet vart ferdig med), `flis` (0 til 4095, bit r·4 + c er ruta i rad r og kolonne c), `K`, `pref`, `fyll`, `trykk`, `omdelt` (tal på stempelbyte), `ms` og `logg`.
- `logg`: kvar handling som `[ms, "t", rute]` for eit trykk eller `[ms, "s", stempel]` for eit utdelt stempel.

Fila inneheld ikkje namn, e-post eller opplysningar om eininga.

## Etterprøving

Alle tal står i `sjekk.txt`. γ er draget mot korte skildringar, og 0 tyder ingen rest. Intervalla er 90 % med jackknife over makarar.

- **A. Ingen rest, 1 000 makarar.** Sting −0,008 [−0,034, +0,019]. Stempel −0,031 [−0,053, −0,010]. Intervallet for stempelet bommar på null i dette utvalet. F syner at det er tilfeldig. Etter dei registrerte reglane ville dette utvalet hamna i utfall 3, ein rest i eitt verktøy, og ingen påstand ville vorte sett fram.
- **B. Planta rest på 0,1.** Funnen i båe verktøya: +0,102 og +0,101.
- **C. Feil erklært grammatikk.** Makarane brukar dei to spegelstempla tre gonger så ofte som erklært. Med erklært grammatikk vert resten i stempelet −0,316, som i tørrkøyringa i artikkelen (−0,32). Med grammatikken målt i kalibreringa vert han +0,002. Kalibreringa gjer altså jobben sin.
- **D. 200 små forsøk à 250 makarar.** Utan rest slår regelen «γ > 0 i båe verktøy» til i 0,5 % av forsøka. Med rest på 0,1 slår han til i 93,5 %.
- **E og G. Designeffekt.** Med like makarar er han 1,03 i snitt og opp til 1,16 av rein tilfeldigheit i eit forsøk med 400 makarar. Med ulik smak mellom makarane stig han til 1,58 og 1,82.
- **F. Er estimatoren forventingsrett?** Med 160 000 band per verktøy og ingen rest vert γ̂ +0,0033 og −0,0032. Venta standardavvik er om lag 0,0034.

Roboten si økt (`okter/robot-e36a80d6.json`) går gjennom `analyse.py` utan feil. Roboten fyller få ruter, og analysen fangar det: fyllsannsynet i kalibreringa vert 0,33 og 0,34 mot erklært 0,50.

## Kjende veikskapar

- Vektene for motorkostnad og landskap i analysen er modellen sine plasshaldarar. γ̂ frå ekte økter er difor ikkje ei prøve før landskapet er målt av eit panel og motorkostnaden er rekna frå loggen.
- Analysen reknar ikkje γ̂ med færre enn tre makarar og hundre band per verktøy.
- Ingen menneske har prøvd instrumentet enno.
