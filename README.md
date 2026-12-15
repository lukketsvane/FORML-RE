# FORMLÆRE

Ei prøvbar lære om form. Alt arbeidet ligg her: traktaten, tekstane som byggjer på han, prøvene på helleristingar, stolar og sortering, og laboratoria.

[Les traktaten](https://traktat.iverfinne.no/) · [Last ned PDF](https://traktat.iverfinne.no/traktat/formlaere.pdf)

## Mapper

| Mappe | Innhald |
| --- | --- |
| [`traktat/`](traktat/) | Traktaten. Kjelda for traktat.iverfinne.no. Sjå [traktat/README.md](traktat/README.md). Vercel og testane byggjer herifrå, så mappa skal ikkje flyttast. |
| [`tekstar/`](tekstar/) | Artiklar, bøker og omsetjingar. |
| [`studiar/`](studiar/) | Empiriske prøver: helleristingar, stolar og sortering. |
| [`lab/`](lab/) | Interaktive sider. |
| [`research/`](research/) | Forskingssløyfer, motprøver og metakartlegginga av nordisk designforsking. |
| [`figures/`](figures/) | Figurar som fleire tekstar deler. |
| [`lyd/`](lyd/) | Lydversjonar av tekstane og skriptet som lagar dei. |
| [`references/`](references/) | Felles bibliografi (BibTeX). |

## Tekstar

| Tekst | Mappe |
| --- | --- |
| *Who pays for form?* Engelsk, 87 s., versjon 5 (14.12.2026). Grunnlagsartikkel med flisverda, rekneskapen og den avgjerande prøva. | [`tekstar/who-pays-for-form/`](tekstar/who-pays-for-form/) |
| *Formlære. Grunnlaget for ein substrat-uavhengig formvitskap.* 17 s., april 2026, utkast til Formakademisk. | [`tekstar/formakademisk/`](tekstar/formakademisk/) |
| *Form følgjer omsorg* / *Care as Compass.* 14 s., nynorsk og engelsk. | [`tekstar/grunnlagsartikkel/`](tekstar/grunnlagsartikkel/) |
| *STOLAR. Ein open geometrisk database av 2 048 europeiske stolar (1280–2024).* 10 s. | [`tekstar/data-descriptor/`](tekstar/data-descriptor/) |
| *Proporsjonsgrammatikk og formgjevarkompetanse.* 4 s. | [`tekstar/proporsjonsgrammatikk/`](tekstar/proporsjonsgrammatikk/) |
| *Forma som lesbart arkiv. Ei formlære-analyse av åtte brettspel.* 4 s. | [`tekstar/check-or-checkers/`](tekstar/check-or-checkers/) |
| *Atlas over FORMLÆRE. Ei grafisk grammatikk over traktaten.* 16 s. | [`tekstar/formskrift-atlas/`](tekstar/formskrift-atlas/) |
| *Grunnlaust. Ei kritisk historie og teori om designfaget.* 312 s., manus. | [`tekstar/grunnlaust/`](tekstar/grunnlaust/) |
| *FORMLÆRE. A tractatus on form.* Engelsk omsetjing, 44 s. Eldre enn den gjeldande traktaten. | [`tekstar/traktat-en/`](tekstar/traktat-en/) |
| *Formlære: eit forskingsprogram for designfaget.* Programartikkel, utkast. | [Claude Doc](https://claude.ai/artifact/UpePiLWAVSxecVitnVRy1R) |

## Studiar

### Helleristingar

Data: [petroglyf.iverfinne.no](https://github.com/lukketsvane/petroglyf.iverfinne.no) og datasettet `lukketsvane/petroglyf` på Hugging Face. Sjå [studiar/helleristingar/](studiar/helleristingar/).

| Studie | Mappe |
| --- | --- |
| *Å snakke om form. Skipet i nordisk bergkunst som fyrste prøve.* 51 s., 15.12.2026. Piloten, med alle 11 førehandsregistrerte utfall. | [`a-snakke-om-form/`](studiar/helleristingar/a-snakke-om-form/) |
| *For like til å vere kopiar av kopiar. Handa, berget og forma på 2 671 helleristingsskip.* 20 s. Kor mykje av forma registratoren står for. | [`utforskingar/hender/`](studiar/helleristingar/utforskingar/hender/) |
| *Fem utforskingar.* 12 s. U1–U5. | [`utforskingar/`](studiar/helleristingar/utforskingar/) |
| *Det Levin ville ha gjort.* 25 s. Inngrep i ein modell av kysten, innstigingsprøver og den avgjerande prøva (båt mot F\*). | [`utforskingar/levin/`](studiar/helleristingar/utforskingar/levin/) |

### Stolar

Data: [stolar-db](https://github.com/lukketsvane/stolar-db).

| Studie | Mappe |
| --- | --- |
| *Stolatlas* I og II. 18 s., 13 plater, 9 føreseiingar; 2 held. | [`studiar/stolatlas/`](studiar/stolatlas/) |
| Motprøver og robustheit på stolane (november 2026). | [`research/formlaere-mot-designteori/`](research/formlaere-mot-designteori/) |

### Sortering

| Studie | Mappe |
| --- | --- |
| *Sorteringsrekneskapen.* Levin sine sorteringsalgoritmar, fem førehandsregistrerte prøver. Avslutta med ein uforklart rest. | [`studiar/sortering/sorteringsrekneskap/`](studiar/sortering/sorteringsrekneskap/) |
| *Sorteringsatlas.* Sju plater, A–G. | [`studiar/sortering/sorteringsatlas/`](studiar/sortering/sorteringsatlas/) |

## Lab

| Side | Mappe |
| --- | --- |
| Formlære-laboratoriet. Seks levande plater: sverm, lyskjegle, sortering, granittalgebra, rekneskap, omsorg. | [`lab/formlaere-lab/`](lab/formlaere-lab/) |
| Bandverkstaden v0.1. Instrumentet for verktøybyteprøva på ornament. | [`lab/bandverkstad/`](lab/bandverkstad/) |
| Petroglyf-lab. Lydreaktive eksperiment på 19 488 helleristingsfigurar. | [`lab/petroglyf-lab/`](lab/petroglyf-lab/) |

Opne `index.html` i ein nettlesar. Petroglyf-lab treng i tillegg `lib.json` frå petroglyf-repoet (`website/public/glyf/lib.json`) i same mappe.

## Reglar for repoet

- Eitt verk har éi gjeldande utgåve. Eldre utgåver ligg i git-historia, ikkje som eigne filer.
- Artiklar og bøker av andre ligg ikkje her. Kjeldene står i `references/references.bib` og i `traktat/kjelder.json`.
- Store data ligg i repoa dei høyrer til (`petroglyf.iverfinne.no`, `stolar-db`), ikkje her.
- Byggjefiler frå LaTeX (`.aux`, `.log`, `.out`, `.bbl`, `.blg`) vert ikkje sjekka inn.
