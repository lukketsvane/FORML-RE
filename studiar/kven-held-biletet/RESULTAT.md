# Resultat: kven held biletet?

Éi prøve vart trekt attende før utfallet var opna. Den andre vart uavgjord. Ingen av dei seier noko for eller imot boka.

## H1. Paletten: trekt attende
Prøva kunne seie «fell» i ei verd der 6.6 er sann (sjå `tillegg-1.md`). Utfallet er ikkje opna.

## H2. To tjern: uavgjord
Spørsmålet var kor mykje biletet røper om haldet: éin om det viser alt som held staden, null om det ikkje viser noko.

| Ruter i biletet | Avstand | Rørsler | S | 97,5 prosent-intervall |
|---|---|---|---|---|
| **31 × 31** | **200** | **22 983** | **−1,17** | **−12,84 til 7,04** |
| 31 × 31, fleire fargar | 200 | 9 550 | −1,74 | −5,28 til 9,89 |
| 31 × 31 | 1000 | 7 038 | 0,78 | −14,53 til 3,80 |
| 21 × 21 | 200 | 74 021 | 0,18 | −1,10 til 2,94 |
| 15 × 15 | 200 | 172 063 | 0,19 | −0,19 til 0,86 |

Berre den fyrste rada avgjer. Intervallet femner om både null, ein halv og éin.

### Kvifor ho ikkje gav svar
Der to stader hadde same bilete, vart så å seie kvar rørsle retta på båe.

| | Retta på tvillingen | Ikkje retta på tvillingen |
|---|---|---|
| **Retta på staden** | 22 891 | 43 |
| **Ikkje retta på staden** | 47 | 2 |

Då er det ingen skilnad å gjette på. S er ein brøk, og nemnaren er nær null.

Dei oppdikta verdene i `kalibrering.txt` hadde langt større skilnader mellom stadene enn lerretet. Difor åtvara ikkje kalibreringa oss. Det er feilen vår. Hadde me køyrt heile prøva på éin utskild dag fyrst, hadde me sett at ho ikkje kunne svare, og spart dei andre.

Tala i den andre tabellen er talde om att med ny kode (`kode/ettertelling.py`), skriven etter ordlyden i førehandsregistreringa. Ho tek med alle tvillingane i staden for éin trekt med lodd, og dei få rørslene som fall ut for slump. Ho fann 23 010 rørsler: 22 909 retta på båe, 52 berre på staden, 48 berre på tvillingen og 1 på ingen av dei.

## Ved sida av
- Det planta utfallet som biletet avgjer, gav 0,99. Det som staden avgjer, gav 0,07. Utrekninga er rett; det var ingenting å rekne på.
- Med middelet for kvar time trekt frå er S −0,25.
- På ruter ingen hadde teikna på, kom kvitt att i 6,6 prosent av tilfella. Slumpen skulle ha gjeve 0,7. Anslaget for slumpen er altså for lågt der lerretet er kvitt.

## Funne etterpå
Av alle 4 985 190 fyrste rørsler vart 63 av hundre retta. Der biletet hadde ein tvilling, var det 99,8 av hundre. Bilete som finst to gonger på lerretet, er kan hende nett dei som mange held: flagg, flater, bakgrunnar. Dette er ikkje prøvt, og dei same dataa kan ikkje prøve det.

## Feil undervegs
Den fyrste køyringa stogga på ei tom rute i ein tabell ved sida av. Ho skreiv ikkje ut noko tal. Rettinga står i `hashlogg.txt`.

## Kva som står att
- Om 6.6 held for den som gjev form, er ikkje prøvt.
- Kor mykje biletet røper om haldet, må prøvast der rørsler somme tider vert retta og somme tider ikkje.
- Lerretet frå 2023 er framleis ikkje lasta ned.
