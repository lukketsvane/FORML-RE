# Prov til formlære

`Formlaere.lean` er rota i provbiblioteket. Kvar sats har eit namn og eit fullt uttrykk i Lean. Koplinga frå satsen til det norske språket er ei redaksjonell vurdering som må kunne etterprøvast.

## Kor langt rekk eit prov?

Ved 5.1516 kan ein spørje om berre to steglengder er best. Opne `Formlaere/Gauge.lean` og les `Meets` og `Safe` først. Der står kva me veit om ei avlesing, kva eit prøvesteg er og kva det vil seie å sikre eit heilt stykke. Satsane `Formlaere.Gauge.seventeen`, `six` og `ceiling` i `BestStep.lean` gjev svar for alle reelle steglengder frå null og oppover. `Seventeen.lean` viser nøyaktig kvar garantien brest. Om dei to føresetnadene gjeld eit bestemt instrument, må avgjerast med instrumentet.

Til merknaden ved 6.633 kan ein lese alle føresetnadene i `Formlaere.Laplace.covariance_limit` i `Curvature.lean`. Satsane i `Tangent.lean`, `ExactVariance.lean`, `Exchange.lean` og `Tails.lean` viser kva som kan hende utan den globale nedre grensa.

Ved 6.64311 er det verdt å lese både `test_shared` og `test_rivals` i `Testability.lean`. Eit nytt forsøk kan skilje to forklaringar som begge står att. Å få eit resultat som feller alle forklaringane, er eit anna krav.

| Merke i kjelda | Kva koplinga seier |
| --- | --- |
| `P` | Satsen provar ei matematisk følgje under presise vilkår. Ho kan vere eitt ledd i proposisjonen. |
| `M` | Satsen gjeld ein avgrensa modell av det teksten skildrar. |
| `D` | Eit døme eller motdøme viser at noko er mogleg, eller at ei slutning kan svikte. |
| `H` | Eit mellomresultat. Det kan nyttast i eit anna prov utan å ha eiga adresse i boka. |

`--@` før ein sats knyter han til éi eller fleire adresser. Proposisjonsnummer er lesetilvisingar. Provavhengnader kjem frå dei kompilerte uttrykka. Same adresse kan ha fleire prov av ulike slag. Ein skal difor ikkje leggje saman talet på koplingar og kalle summen mengda prova prosa. `avgrensingar.tsv` gjer greie for rekkjevidda ved kvar adresse, òg der ingen sats er knytt til teksten.

## Køyr kontrollen

Bruk Python 3.12 og Lean med Lake. Med Elan tilgjengeleg vel `lean-toolchain` Lean 4.19.0. `lake-manifest.json` fastset bibliotekversjonane. Ta vare på katalogstrukturen med `tekst/formlaere.tex` ved sida av mappa `lean`. Kommandoane under går frå `lean/` i eit Unix-skal.

```sh
python3 -B -m unittest -v test_audit
lake exe cache get $(sed -n 's/^import \(Mathlib\..*\)$/\1/p' Formlaere/*.lean | sort -u)
python3 -B audit.py
```

Første gongen hentar Lake biblioteka. Kommandoen for mellomlageret kan òg skrivast `lake exe cache get` dersom det er plass til heile Mathlib. Ved vanleg køyring av `audit.py` byggjer Lake sjølv det som manglar.

For å samanlikne med den vedlagde kontrollen i kjeldepakka, byt den siste kommandoen ut med denne.

```sh
python3 -B audit.py --compare kontroll.json
```

Kontrollen stoppar ved avvik. Det nye resultatet går til `build/kontroll.json`. Med PDF-ane, kjeldefilene og Python-pakkane frå `../requirements-build.txt` på plass kan me setje registeret på nytt.

```sh
python3 -B register.py
```

`build/Provregister.html` verkar utan nett. Sidelenkjene føreset at `formlaere.pdf` og `merknader.pdf` ligg ved sida av HTML-fila. `build/register.json` gjev oppslaga som data.

## Kva kontrollen gjer

1. `audit.py` les manuset, forventar unike logiske adresser og kontrollerer at alle lokale modular er med i rota. Han les kvar namngjeven sats, merket og linjenummeret og tek avtrykk av filene.
2. `lake build Formlaere` byggjer biblioteket. `AuditKernel.lean` les dei kompilerte modulane, lagar eit nytt miljø med dei eksterne biblioteka og sender dei lokale trygge deklarasjonane gjennom Lean-kjernen på nytt med `Lean.Environment.replay`. Lokale aksiom, utrygge og partielle deklarasjonar får ingen plass i det nye miljøet. Talet på utelatne kompilatorhjelparar og namna på utelatne spesialiseringar står i rapporten.
3. For kvar namngjeven sats må det liggje føre eit nytt kontrollert prov. `Lean.collectAxioms` følgjer òg indirekte tilvisingar. Berre `propext`, `Classical.choice` og `Quot.sound` er tillatne. Ein plasshaldar som `sorry` eller ei avgjerd ved `native_decide` er utelukka.
4. Rapporten gjev det elaborerte uttrykket for kvar sats og dei næraste namngjevne prova han byggjer på. Sjekken følgjer lokale definisjonar og andre mellomledd fram til den første namngjevne satsen i kvar retning. Han avviser ringar og les kjeldefilene ein gong til før rapporten vert skriven.
5. `register.py` samanliknar kontrollen med satsane og den gjeldande manuskriptteksten. Han kontrollerer òg at trykkfilene, sideadressene og dei innbundne merknadene høyrer til utgåva.

Kontrollen føreset Lean-kjernen og dei fastsette biblioteka. Gjennomlesinga av prov i eit nytt miljø nyttar den same kjernen. Ho kan avsløre eit manglande mellomledd. Eit korrekt prov av ei feil omsetjing frå nynorsk til matematikk kan likevel gå igjennom. Les difor ordlyden, avgrensinga og sjølve satsen i samanheng.

