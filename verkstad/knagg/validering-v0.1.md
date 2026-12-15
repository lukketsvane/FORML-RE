# Knagg #1 v0.1, valideringsrapport (generert av `knagg.py`)

> Måltala frå aksane i `verkstad/briefs/knagg-01.md` (v1.1), rekna på
> geometrien før print. Spenningane er fyrsteordens overslag
> (rektangulært tverrsnitt, last i sadelpunktet, Kt = 2,5 for
> skarpt spor); den fysiske testplanen kalibrerer.

| Måltal | Krav | kraftlinje | kanalisert | medvite-svak |
|---|---|---|---|---|
| Materiale | PETG lastberande; PLA berre svak-variant | PETG | PETG | PLA |
| Vasstett solid | ja | True | True | True |
| Masse | < 40 g | 28 g | 27 g | 26 g |
| Printtid (overslag 9 mm³/s) | < 120 min | 40 min | 39 min | 39 min |
| Utstikk | 60-80 mm | 67 mm | 65 mm | 65 mm |
| Momentarm (sadel) | ~60-80 mm | 59 mm | 59 mm | 59 mm |
| σ maks ved 5 kg | - | 4.4 MPa | 6.7 MPa | 24.2 MPa |
| σ maks ved 10 kg (støyt) | - | 8.8 MPa | 13.5 MPa | 48.5 MPa |
| Tillate spenning (0,85 × σ_y) | - | 40 MPa | 40 MPa | 47 MPa |
| Tryggingsfaktor ved 5 kg | > 2 | 9.0 | 5.9 | 1.9 |
| Predikert brotlast (svak sone) | 8-12 kg | - | - | 10.0 kg |
| Kontaktradius (sadel, indre) | ≥ 8 mm | 10 mm | 12 mm | 12 mm |
| Overheng > 45° (printlege) | < 3 % areal | 0.11 % | 0.11 % | 0.11 % |

Printorientering: liggjande på sida (eksportert slik), laga ligg
i bøyeplanet, den sterke retninga, jf. taksonomien. Tuppradius er
5 mm og under tekstilkravet, medvite: tuppen er ikkje
kontaktsona, og kompromisset skal vere lesbart (2.13).
