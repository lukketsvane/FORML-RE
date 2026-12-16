# Iterativ forbetringssløyfe av FORMLÆRE, runde 3

Dato: 11. desember 2026. Grein: `editorial/nynorsk-sloyfe`. Tredje runde i den kombinerte faglege og litterære revisjonen av nynorskutgåva av *formlære* (`traktat/tekst/formlaere.tex`, `traktat/nettstad/kortversjon.tex` og `traktat/kjelder.json`).

Alle 488 proposisjonsadressene, statusbokstavane (`d`, `a`, `t`, `o`, `i`), kjeldemarkørane (`\kjelder{...}`), `\notat{intro-1}` og alle låste likningar er uendra.

### Behaldne

1. **Samrøystes aksept, likevektsvilkår og «Vekt er ikkje hald» (`kortversjon.tex`, `kjelder.json`)**
   - *Før (`kortversjon.tex` føreseiing 5 og `prop-7-174` `(v)`):* «Sannsynet for å godta eit steg oppover fell eksponentielt med den estimerte skilnaden og avheng ikkje av vegen fram til steget.»
   - *Etter (`kortversjon.tex` føreseiing 5 og `prop-7-174` `(v)`):* «For éin agent og $r_A=1$ fell sannsynet for å godta eit steg oppover eksponentielt med den estimerte skilnaden og avheng ikkje av vegen fram til steget.» (I `prop-7-174` med tillegg: «Ved samrøystes godkjenning av mange agentar (6.633) er aksepten eit produkt av minimum, ikkje eit enkelt eksponentialledd.»)
   - *Før (`kortversjon.tex` føreseiingsinnleiing og `prop-7-174`):* Føresetnadene om stasjonaritet og reversibilitet (`6.64`, `6.641`) stod ikkje nemnde saman med føreseiingane som nyttar `P`.
   - *Etter:* `kortversjon.tex` føreseiingsinnleiing: «... føreseiingane som nyttar likevektsfordelinga $P$, føreset at vilkåra står faste og overgangane er reversible og når $P$:»; `prop-7-174`: «Føreseiingane som nyttar likevektsfordelinga P ((i)–(iv), (vi), (viii) og delen frå 6.74 i (ix)), føreset faste vilkår, reversible steg og blanding fram til P (6.64, 6.641).»
   - *Før (`kortversjon.tex` følgje *Vekt er ikkje hald*):* «Skal summen ikkje kunne vege opp eit slikt avvik, må forma vere stengd ute frå $D$, ikkje berre vekta ned.»
   - *Etter:* «Innanfor denne additive modellen med endeleg $\beta$ kan inga omvekting stengje forma heilt ute så lenge ho ligg i $D$.»
   - *Funksjon og motlesing:* Ryddar tre matematiske presisjonsbrot i apparatet. Ved fleiragentgodkjenning i `6.633` er aksepten eit produkt av minimum, så det enkle eksponentialfallet i `5.7` gjeld for éin agent og `r_A = 1`. Føreseiingane som nyttar `P`, vert eksplisitt knytte til faste vilkår, reversibilitet og blanding (`6.64`, `6.641`). Og *Vekt er ikkje hald* i `kortversjon.tex` hevdar ikkje lenger sterkare naudsynt utestenging enn `7.241` og `6.67` ber, men held fast på at inga omvekting kan gje `P(x) = 0` innanfor den additive modellen med endeleg `\beta`.

2. **Punktontologi og observasjonseining i formrommet (`1.31`, `1.32`, `6.601`, `kortversjon.tex`, `prop-6-6`)**
   - *Før (`1.31 [d]`):* «Mengda av alle moglege konfigurasjonar i ein klasse er formrommet \(𝕄\) til klassen.\kjelder{2,10,20}»
   - *Etter (`1.31 [d]`):* «Mengda av alle konfigurasjonar som lèt seg skildre innanfor ein klasse, er formrommet \(𝕄\) til klassen.\kjelder{2,10,20}»
   - *Før (`1.32 [d]`):* «Kvar konfigurasjon i klassen er eitt eksakt punkt i \(𝕄\), posisjonen hans. Kvar akse i formrommet er ein målbar eigenskap.»
   - *Etter (`1.32 [d]`):* «Under den valde abstraksjonen er kvart punkt i \(𝕄\) ein formtype, og kvar konfigurasjon har posisjonen sin der: tilfelle som berre skil seg i eigenskapar analysen ser bort frå, fell i same punkt. Kvar akse i formrommet er ein målbar eigenskap.»
   - *Før (`6.601 [d]`):* «D er formene som kan nåast frå startforma med tillatne steg utanfor V. \(μ_{\mathrm{SG}}\) er grunnfordelinga over dei, \(w_i\) innverknaden til agent \(i\), og \(\hat\Lambda_i\) vurderinga hans.»
   - *Etter (`6.601 [d]`):* «... Kva som tel som éi eining i \(P\), må fastsetjast før prøva.» (Med samsvarande presisering i `kortversjon.tex` `[Klasse og formrom]` og i `prop-6-6`: «Kvar empirisk bruk må på førehand fastsetje kva som tel som éi observasjonseining i P (til dømes eit designval, ein modell eller eit produsert eksemplar), og at vilkåra, D og estimata står faste over utvalet.»)
   - *Funksjon og motlesing:* Løyser spenninga mellom `1.31` («alle moglege») og `1.42` (`V` som logisk skildra, men materielt utelukka posisjonar), knyter `1.32` til abstraksjonen i `1.212` og omgrepet `formtype` (`5.011`, `5.012`), og fastset at observasjonseininga for `P(x)` må gjevast før prøva (`6.601`, `prop-6-6`), utan å røre `kort.html`-utvalet.

3. **Epistemiske overgangar og einskapleg terminologi for `U` (`1.54`, `kortversjon.tex`, `prop-1-54`)**
   - *Før (`1.54 [t]`):* «Den epistemiske rørsla har fire retningar.\kjelder{16,17} / ... / Berre prøve, eller slutning frå det prøvde, gjer eit tenkt alternativ kjent.»
   - *Etter (`1.54 [t]`):* «Utvidinga av det tenkte og det kjende har fire retningar.\kjelder{16,17} / ... / Berre prøve, eller slutning frå det prøvde, gjer eit tenkt alternativ kjent. Tap og gløymsle flyttar grensene motsett veg.»
   - *`kortversjon.tex` (`[Kunnskapsstand]`):* Erstatta «utenkt» med «utenkjeleg» i samsvar med definisjonen *Det utenkjelege* (`1.5`, `1.51`, `1.53`), og samordna omtalen av dei fire retningane med utvidinga og tapet i `1.54` (òg presisert i `prop-1-54`).
   - *Funksjon og motlesing:* Tek bort konflikten mellom den C–K-lånte påstanden om fire retningar og kunnskapstapet i `4.41`, `5.5212` og `7.041`, medan `1.54` beheld sitt presise framsteg frå runde 1 (`Berre prøve, eller slutning frå det prøvde...`).

4. **Kollektiv agens og delt spenning (`6.1231`, `7.28`)**
   - *Før (`6.1231 [t]`):* «Delt spenning er nødvendig for at mange skal telje som éin, men ikkje nok. Samlinga må halde som éin under forstyrring.»
   - *Etter (`6.1231 [t]`):* «Felles avvik eller delt spenning gjer ikkje åleine at mange tel som éin. Samlinga må òg halde målet som heilskap under forstyrring.»
   - *Før (`7.28 [t]`):* «Eit fag er éin agent berre der svikten hos éin kjem tilbake som avvik hos dei andre. Etterprøvinga er denne tilbakeføringa. Utan henne er faget mange agentar under eitt namn.»
   - *Etter (`7.28 [t]`):* «Eit fag utan overordna styring er éin agent berre der svikten hos éin kjem tilbake som avvik hos dei andre. Etterprøvinga er denne tilbakeføringa; utan henne er faget mange agentar under eitt namn.»
   - *Funksjon og motlesing:* Fjernar den modale sjølvmotseiinga mellom `6.1231 [t]` / `7.28 [t]` på den eine sida og `6.123 [d]` (`5.11` som heilskap), `6.111` / `6.751` (hierarkisk styring utan delt spenning) og `6.75` (gjensidig omsorg med adresse) på den andre. Status `t` står fast i begge proposisjonane.

### Forkasta

1. **Å døype om *det utenkjelege* `U` til *det utenkte* i `1.5`, `1.51`, `1.53`:** Avvist. Trass i at `U` femner det som enno ikkje er tenkt, er «det utenkjelege» eit etablert grunnomgrep i traktaten (`endringsnotat-2026-11-11.md` held det fast med vilje). Å føre `kortversjon.tex` line 90 frå «utenkt» til «utenkjeleg» gjev einskap utan å rive opp terminologien i del 1.
2. **Å skrive inn «utan overordna styring» som nødvendigheitsvilkår for `delt spenning` i `6.1231`:** Avvist etter filosofisk motlesing. Sjølv utan sentral styring kan delar regulere som éin heilskap gjennom *omsorg med adresse* (`6.75`), medan `6.121` definerer `delt spenning` utan adresse (`6.1214`). Difor er den reine tilstrekkelegheitsskjerpinga («Felles avvik eller delt spenning gjer ikkje åleine at mange tel som éin...») logisk tett under `6.12`, `6.123` og `6.75`.
3. **Å oppretta eit nytt `prop-6-601`-notat i `kjelder.json` eller å endre `1.42 [d]`:** Avvist. `1.42` er alt presis når `1.31` gjeld konfigurasjonar som lèt seg skildre, og å leggje vilkåret om observasjonseininga inn i `6.601` + det eksisterande `prop-6-6` held dei 782 PDF-destinasjonane og strukturen i `kjelder.json` uendra.

### Heilskap

Dei fire tverrgåande P2-spenningane frå Prioritet 1 i `SPEC.md` er no løyste på tvers av `formlaere.tex`, `kortversjon.tex` og `kjelder.json`: føreseiing (v) og likevektsvilkåra i registeret og kortversjonen stemmer med `6.633` og `6.64`; `[Vekt er ikkje hald]` i kortversjonen svarar eksakt til den additive modellen og `7.241`; punkt- og einingsomgrepet i `1.31`, `1.32` og `6.601` bind formtype og observasjonseining saman; `1.54` rommar kunnskapstapet i del 4–7; og `6.1231`/`7.28` står utan modalkonflikt mot `6.123`, `6.111`, `6.75` og `6.751`.

### Uvisse / Til runde 4

- **Prioritet 2 til runde 4 (avgrensingar i del 2–5 og del 7):**
  1. `5.132 [t]` (kompetanseomgrepet før `5.15 [d]`), `5.4011 [t]` (innføring av struktur- og funksjonsparametrar), `5.52 [t]` («Læring kan endre `\kappa(A)`»), `5.521 [t]` (likegyldigheit vs kapasitet/blindskap), `5.5102 [t]`.
  2. Del 2–4: `2.201 [o]`, `3.12 [a]`, `3.41 [t]`, `4.12 [t]`.
  3. Del 6–7 & programmatisk gjennomsyn: `6.6722 [t]`/`prop-6-6722`, `6.753`/`6.755`, `7.173`/`7.174` (eksplisitt merknad i `7.174` om at føreseiingane ikkje er prøvde i denne utgåva), samt `Føreord`, `6.2`–`6.5` og `Etterord` i ein siste heilskapsgjennomgang.
- **Testar og WSL-bygg:** Ventar på oppdatering av `tests/test_claim_consistency.py` og fullt `build.py all` + `check-generated` + portabelt XeLaTeX-bygg i WSL.
