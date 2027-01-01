# Førehandsregistrering: kven held biletet?

Registrert: 2027-01-01T04:45:14Z (UTC), før noko utfall er opna.

Formlære ber faget seie på førehand kva som ville felle det det trur. Her gjer ho det sjølv. To setningar vert prøvde på folk som gjev form i lag: r/place i april 2022, der vel ti millionar kontoar sette 160 millionar strekar på det same lerretet på tre og eit halvt døgn.

## Kva som er kjent
- [Dataa](https://placedata.reddit.com/data/canvas-history/index.html) har lege opne sidan 2022. Kontrollsummane for dei 79 filene står i `kode/teljing.json`.
- Me har sett kor mange strekar, kontoar og fargar det er, når dei nye fargane og dei nye delane av lerretet kom, kor mange par og tvillingar kvar prøve får, og kor mange fargar som finst i bileta.
- Me har ikkje sett kva for ein farge som kom fyrst i noko par, og ikkje om noka rute vart retta.
- Koden er prøvd på oppdikta verder der fasiten er kjend. Utfalla der står i `kalibrering.txt`.
- Me har leitt etter dei to tala i litteraturen om r/place og ikkje funne dei.

## H1. Paletten
Proposisjon 6.613: Eit tredje alternativ endrar ikkje forholdet mellom to andre. Det er den fyrste føreseiinga i boka. Boka seier òg at 6.6 fell om 6.613 fell.

Lerretet opna med seksten fargar. Åtte nye kom etter 28,41 timar, og åtte til etter 55,06 (frå 1. april 2022 kl. 12.00 UTC).

- Paret: den siste streken til ein konto med ein gamal farge i dei to timane før skiftet, og den fyrste i dei to timane etter, når båe ligg i det same feltet på 25 × 25 ruter. Kvar konto gjev høgst eitt par. Berre det lerretet som var der frå starten, er med.
- Målet k: null om dei nye fargane tek like stor del frå kvar gamal, éin om alt dei tek, kjem frå dei gamle fargane dei liknar. Likskapen er exp(−ΔE/10), der ΔE er fargeavstanden CIEDE2000.
- Nullstader: tidspunkt der ingen ny farge kom, 18 for det fyrste skiftet og 12 for det andre. Middelet av k der vert trekt frå. Spreiinga mellom dei går inn i uvissa.

Spådom: k ligg mellom −0,10 og 0,10 ved båe skifta.

**H1 fell dersom** heile 97,5 prosent-intervallet ligg over 0,10 eller under −0,10 ved minst eitt av skifta. **H1 står dersom** 95 prosent-intervallet ligg mellom −0,10 og 0,10 ved båe. Elles er ho uavgjord.

Lerretet vart større i same stund som fargane kom. Paret held konto og felt fast, men ikkje det som stod att å teikne.

## H2. To tjern
Proposisjon 5.0121: Forma viser ikkje kva som held henne. At det kan vere slik, er vist med to tjern (5.01211) og treng inga prøve. Her er spørsmålet kor mykje biletet likevel viser, der folk gjev form i lag.

- Rørsla: Ei rute har stått urørt i minst ein time. Ein konto som ikkje har gjort det før, set ein annan farge. Ruta er retta når ein annan konto set den gamle fargen att innan ti minutt. Sjansen for at det hender av slump, vert trekt frå. Ein strek som gjev ruta att den førre fargen hennar, er eit seint nei og ikkje ei rørsle.
- Dei to vitna: Éin til tre timar etter vert den same staden (5 × 5 ruter) rørt på nytt. Det eine vitnet er den førre rørsla på staden. Det andre er ei rørsle høgst ein halv time unna i tid og minst 200 ruter unna i rom, der biletet var det same, rute for rute, 31 ruter på kvar kant.
- Målet S: samvariasjonen mellom tvillingen og den nye rørsla, delt på samvariasjonen mellom staden og den nye rørsla. Viser biletet alt som held staden, er S éin. Viser det ingenting, er S null.

Spådom: S er under 0,50.

**H2 fell dersom** heile 97,5 prosent-intervallet ligg over 0,50. **H2 står dersom** heile ligg under 0,50, og samvariasjonen på staden er over null. Elles er ho uavgjord.

Det er 22 983 rørsler med tvilling. I 58 prosent av bileta deira er det berre éin farge.

Eit større bilete kan vise meir. Går prøva imot 5.0121, veg det difor tungt. Går ho for, veg det lett. Det som er likt i 31 × 31 ruter, treng ikkje vere likt i heile figuren.

## Ved sida av
Desse vert oppgjevne og avgjer ingenting:
- H1 utan kravet om same felt, og 200 lokkeprøver der likskapen er stokka om.
- H2 med 21 × 21 og 15 × 15 ruter, med éin og med fleire fargar i biletet, og med middelet for kvar time trekt frå.
- Eit planta utfall som biletet avgjer, eit som staden avgjer, og ruter ingen hadde teikna på, der berre slump kan rette.

## Haldne utanfor
Rutene moderatorane fylte. I H2 dei to fyrste timane etter kvart fargeskifte, den siste halvtimen før lerretet vart kvitt, og ruter kontoen retta sjølv.

## Bindingar
- Vindauge, mål, utsnitt, grenser og frø står i koden, og koden er låst i `hashlogg.txt`.
- Utfallet vert prenta i boka same kva veg det går. Fell H1, vert 6.6 ført opp som felt her. Fell H2, skal det stå ved 5.0121.
- Ei forklaring som vert funnen etterpå, er ei ny registrering og treng nye data. Lerretet frå 2023 er ikkje lasta ned og er spart til det.
- Kontoar er ikkje folk, og somme er robotar. Ei rute som vert teikna over, kan vere noko nytt og ikkje eit åtak.
- Berre samla tal vert lagde ut.

## Køyre det
```
python kode/01_hent.py && python kode/02_ordne.py
python kode/palett_ekte.py prov ordna tal/paletten.json
python kode/tjern_ekte.py prov ordna tal/tjern.json
```
