# Iterativ forbetringssløyfe av FORMLÆRE, runde 1

Dato: 10. desember 2026. Grein: `editorial/nynorsk-sloyfe`. Første runde i den kombinerte faglege og litterære revisjonen av nynorskutgåva av *formlære* (`traktat/tekst/formlaere.tex`, `traktat/nettstad/kortversjon.tex`, `traktat/kjelder.json` og `traktat/ordliste.json`).

Alle 488 proposisjonsadressene, statusbokstavane (`d`, `a`, `t`, `o`, `i`), kjeldemarkørane (`\kjelder{...}`) og låste likningar er uendra.

### Behaldne

1. **P1-e: landskapet i valmodellen mot faktisk avvik og filtrering (`5.1301`, `6.13`, `6.613`, `kortversjon.tex`)**
   - *Før (`5.1301`):* «Å gå ned i estimert mål-avvik fører ned i det verkelege landskapet berre så langt estimatet er rett og det valde kan gjennomførast.»
   - *Etter (`5.1301`):* «Å gå ned i estimert avvik minskar det faktiske avviket berre så langt estimatet ordnar alternativa rett og det valde kan gjennomførast.»
   - *Før (`6.13`):* «Agenten vel; landskapet filtrerer.»
   - *Etter (`6.13`):* «Agenten vel; substratet og dei andre filtrerer.»
   - *Før (`6.613`):* «Landskapet har ein del agentane ber gjennom vurderinga …»
   - *Etter (`6.613` og `kortversjon.tex` følgja *Odds og landskap*):* «I valfordelinga har landskapet ein del agentane ber gjennom vurderinga …»
   - *Funksjon og motlesing:* Skil utan nye kunstord mellom vallandskapet `Λ` (bygt av `Φ` og `λ_SG`) og det faktiske utfallet i møtet med substratet og andre agentar. `5.1301` krev no berre rett ordning av alternativa, i samsvar med `6.6741` og `6.712`. Tapet er at den retoriske speglinga mellom `5.1301` og `3.1` vert tona ned til fordel for eintydig omgrepsbruk.

2. **P1-f: formell kopling frå den epistemiske partisjonen `Π = (K, C, U)` til overgangskjernen (`5.72311`, `kortversjon.tex`)**
   - *Før (`5.72311`):* «Grammatikken ber genereringa. Landskapet ber vektinga. Kapasiteten ber gjennomføringa. Kunnskapsstanden avgrensar kva som kan føreslåast, og kor rett det vert vurdert.»
   - *Etter (`5.72311`):* «Grammatikken ber forslaga \(q_A\), vurderinga og vilkåra vektinga, og kapasiteten gjennomføringa. / Kunnskapsstanden \(\Pi\) avgrensar dei: eit føreslått steg \(x'\) med \(q_A(x,x')>0\) ligg i \(K\cup C\), eit uskilt omsyn står utan vekt, og i \(K_{A,k}\) følgjer \(\hat e_{A,k}\) grensa til \(K_{A,k}^{+}\) under prøvevilkåra, så feil godkjenning der ligg i \(C_{A,k}\).»
   - *Funksjon og motlesing:* Fjernar den reine oppattakinga av `5.7231` og gjer `Π` til ein prøvbar avgrensar på `q_A`, `ω_k` og `ê_{A,k}` (same bruvilkår lagde til *Overgangskjerne* i `kortversjon.tex`). Den kompromisslause lesaren merkjer at skøyten rundt `5.72` framleis er tett, men setningane ber no eige innhald.

3. **P1-g og P2: spor, uverna utelatingar og forløp (`7`, `7.1`, `7.24`, `7.3`)**
   - *Før (`7`):* «Forma viser kor langt omhugen rakk.» (Same vending i `7.3`.)
   - *Etter (`7` og `7.3`):* «Forma ber spor etter kor langt omhugen rakk.» / «… dei ber spor etter kor langt omhugen rakk.»
   - *Før (`7.1`):* «… utelatingar i arbeidet gjev systematiske feil under dei trykka som vart utelatne.»
   - *Etter (`7.1`):* «… uverna utelatingar i arbeidet gjev systematiske feil under dei utelatne trykka.»
   - *Før (`7.24`):* «Kor mykje den andre talde, viser forma.»
   - *Etter (`7.24`):* «Kor mykje den andre talde, viser forma først mot alternativa og forløpet.»
   - *Funksjon og motlesing:* Tek bort sjølvmotseiinga mot `7.02`, `7.11` og `6.671`. Den litterære lesaren godtek `ber spor etter` fordi det peikar direkte mot merke- og spor-motivet i `7.03`, `7.031` og *Etterord*.

4. **P2-samordning i `Føreord`, `1.54`, `2.141` og `6.63`**
   - *`Føreord` (2. og 7. avsnitt) og `2.141`:* Skil funksjon som avgrensing av klassen frå funksjon som gradert omsyn; presiserer at `5.232` gjeld det som fell utanfor omhug eller kapasitet (`H_0`).
   - *`1.54`:* «Berre prøve, eller slutning frå det prøvde, gjer eit tenkt alternativ kjent.» (Samordna med `1.52` og `6.6411`.)
   - *`6.63`:* «Vert grammatikk, grunnfordeling og vurdering fastsette og prøvde kvar for seg, kan ein feil finnast i eitt ledd.»

5. **Synkronisering av `kortversjon.tex`, `kjelder.json` (`prop-7-174`) og `ordliste.json` (`valaksiomet`)**
   - `kortversjon.tex`: Erstatta «Materiell (ontologisk) deling» med «Historisk og materiell deling» (i samsvar med `1.4` og `1.2453`), og la til vilkåret «når forholdet mellom grunnvektene står fast» i *Odds og landskap* og føreseiing 1.
   - `prop-7-174`: Føreseiing (i) krev no fast forhold mellom grunnvektene (`6.614`), og sluttmerknaden til (iii) viser til «når den frie vekta aukar» (`6.674`).
   - `valaksiomet` i `ordliste.json`: Koplinga til `6.6` har no vilkåret om fast forhold mellom grunnvektene.

### Forkasta

1. **Innsnevring av det nærliggande moglege i `1.432 [d]` («som framleis kan takast opp att»):** Avvist. `1.41` og `1.432` definerer den strukturelle arkivgrensa `∂B_t` i formrommet. Å blande henne saman med kva agentar i dag maktar (`κ(A)`), ville øydeleggje skiljet i `5.51` og `5.5212` (at eit handlag kan gå tapt i agenten medan forma framleis står i arkivet) og oversjå reversibel utforsking i skisser (`6.6411`).
2. **Omformulering av `6.732 [t]` («har ei ubestemt vurdering» i staden for «vil ingenting»):** Avvist etter litterær og filosofisk motlesing. Setninga «To som berre vil det den andre vil, vil ingenting» er ei berande traktatlinje (òg i `/kort/` og figurteksten), medan det eksakte matrisevilkåret alt står i `kortversjon.tex` og noten til `6.73`.
3. **Nye samansette fagord («vallandskap» mot «følgjelandskap») for P1-e:** Avvist. Å døype om `3.1` til «vallandskap» ville skape ei ny kløft mot tidlegare delar (`3.1`, `4.01`) som alt brukar «landskapet». Å kalle det faktiske utfallet «det faktiske avviket» i `5.1301` og avgrense dekomponeringa i `6.613` til «i valfordelinga» løyser tvitydinga utan nye tekniske nylagingar.

### Heilskap

Etter denne runden talar hovudtraktaten, den matematiske kortversjonen, føreseiingsregisteret i `prop-7-174` og ordlista med éi røyst om tre kjernepunkt: kva den materielle-historiske delinga gjeld (`1.4` mot `1.2453`), korleis `6.614` avheng av grunnvektene, og kva skøyten `5.72311` bind til `Π`. Samstundes er overgangen frå val (`5.7`, `6.6`) til spor og etterprøving (`7`, `7.1`, `7.24`, `7.3`, *Etterord*) rydda slik at del 7 ikkje lenger lovar å lese omhuget direkte ut av forma åleine.

### Uvisse

- Desse vurderingane er gjorde av éin modell i tre kritiske roller og ventar på menneskeleg nærlesing før fletting til `main`.
- **Til runde 2:**
  1. Inngangen til kjernelikninga etter `5.6321`–`5.641` (`5.7` kjem framleis brått etter dødsbolken).
  2. Tetta av oppramsingar i skøyten `5.72`–`6.001` og spørsmålet om dei fem ulike tredelingane der.
  3. Dei fire skilda påstandane om at val ikkje er følgje (`5.703`, `6.611`, `6.661`, `6.68`), om dei kan gjevast ei klarare progresjonsrekkje eller strammast inn.
