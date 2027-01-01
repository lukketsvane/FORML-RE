# formlære

`tekst/formlaere.tex` er den samla kjelda til traktaten. Hovudskriftet følgjer argumentet frå 1 til 7.5. Prov, døme og utleiingar ligg i følgjeskriftet, under nummeret til den proposisjonen dei høyrer til. Teikningane følgjer adressene der dei vert brukte.

Føreordet står før den første satsen, etterordet etter den siste. Lesekode, utleiingar, teiknforklaringar, ordliste, merknader og kjelder ligg i eit eige skrift. Oppslaga og provregisteret nyttar dei same adressene. Proposisjonane vart nummererte på nytt utan hol 23. og 31. desember 2026 og 1. januar 2027. Tabellane mellom gamle og nye nummer står i `endringsnotat-2026-12-23.md`, `endringsnotat-2026-12-31.md` og `endringsnotat-2027-01-01.md`. `apparatusPropositions` i `edition.json` vel kva proposisjonar som vert sette i følgjeskriftet; dei vert ikkje sletta frå kjelda eller dokumentmodellen. Bilete og tilvisingar følgjer den same delinga.

`formlaere-samla.pdf` har begge skrifta i éi fil, med eigne innhaldssider og lenkjer på tvers. Vil ein lese dei kvar for seg, lyt `formlaere.pdf` og `merknader.pdf` liggje ved sida av kvarandre med dei kanoniske filnamna, så tilvisingane mellom dei verkar. Dei to ligg òg i den portable LaTeX-pakka. `formlaere-en-samla.pdf` er den same samlinga på engelsk.

## Å arbeide med teksten

| Fil | Innhald |
| --- | --- |
| `tekst/formlaere.tex` | Tittel, forfattaropplysningar og alle proposisjonar med matematikk, formatering og kjeldemarkørar. |
| `tekst/foreord.tex`, `tekst/etterord.tex` | Føreordet og etterordet. Den fyrste `\section` er tittelen, dei andre er avsnittstitlar. `\bigskip` rett føre eit avsnitt gjev ei open line. |
| `engelsk/` | Den engelske utgåva: proposisjonane, dei to essaya, merknadene, ordlista, kjeldeinnførslene og orda i teikningane. |
| `tekst/merknader.tex` | Lesekode, teikn i modellen og merknader til føreordet og etterordet. |
| `kjelder.json` | Bibliografi og merknader. Proposisjonsnummer er stabile tilvisingar. |
| `figurar.json` | Plassering og omtale av kvar teikning. Filene ligg under `nettstad/illustrations/`. |
| `ordliste.json` | Omgrep med ID, forklaring og tilvisingar. |
| `edition.json` | Opplysningar om utgåva. `traktatform` vel den samanhengande teksten og eit eige skrift med merknader. `backCover` er nummeret til den proposisjonen som står bak på boka. |
| `ressurssider/sida.html`, `ressurssider/page.html` | Arket etterordet krev til kvar leveranse, på norsk og engelsk. Det vert ikkje ein del av boka. Nettstaden har det på `/sida/` og `/page/`. |
| `lean/` | Formelle satsar, kontroll av prova og kjelde til det elektroniske registeret. Sjå [kontrollrettleiinga](lean/README.md). |

Traktaten er ei form. Kvar prenta proposisjon er ei allmenn setning i notid om omgrepa til boka. Eit omgrep kjem inn med definisjonen sin og er ikkje i bruk før det. Ein proposisjon tek opp eit ord frå den føregåande, og nummeret seier kva han er ein merknad til. Dømet står i setninga det gjeld, i ein kort parentes eller i merknadene. Nokre få proposisjonar er lange og tek lesaren gjennom ein tanke steg for steg. Har ein annan tenkt det same eller det motsette, står namnet der, og `kjelder.json` seier kvar det er henta.

Skriv kvar proposisjon direkte. Lat påstanden bere dei vilkåra ein treng for å lese han rett. Ei avgrensing som avgjer om slutninga held, må vere synleg i traktaten. Utleiingar, litteratur og vidare samanlikning kan få plass i merknadene.

```latex
\begin{formproposition}{1.323}{t}
Kvar akse er målt utanfrå; kva noko er innanfrå, har ingen akse.
\grunnlag{1.231,1.235}
\end{formproposition}
```

Statusane er `d` for definisjon, `a` for postulat eller hypotese, `t` for følgje under oppgjevne vilkår, `o` for observasjon og `i` for illustrasjon. Desse opplysningane står i kjelda og i dei to registra. `\grunnlag{…}` på siste lina nemner dei proposisjonane han byggjer på, utanom dei han er ein merknad til. Dei vert prenta i satsregisteret og ikkje i traktaten. Bygget stoggar om ein proposisjon byggjer på noko som kjem etter han. Ei tom line skil avsnitt innanfor ein proposisjon. Utskrifta nyttar innrykk. Nummeret står åleine i margen.

Skriv matematikk som `\(a+b\)` i ei line eller `\[ ... \]` i ei eiga likning. Prosauttrykk tek `\emph{kursiv}` og `\textbf{feit}`. Vern spesialteikn med `\%`, `\&` og `\_`. Eit `~` er hardt mellomrom. Parseren avviser ukjende kommandoar og uavslutta grupper. Makrodefinisjonar og vilkårleg `\input` høyrer til byggjarane.

Kvar ny adresse treng ei rekkje i `lean/avgrensingar.tsv`. Adressene som høyrer saman, står i desimal rekkjefølgje. Ved endring av ei eksisterande adresse må både den gamle koplinga til prov og sjølve rekkjevidda lesast på nytt. Sjekk òg dei historiske kontrollane i `tests/`. Dei opphavlege adressene og dei medvitne tillegga er registrerte kvar for seg.

## Engelsk utgåve

`engelsk/formlaere.tex`, `engelsk/foreword.tex`, `engelsk/afterword.tex` og `engelsk/notes.tex` følgjer dei norske filene avsnitt for avsnitt. Byggjaren stoggar om dei to språka skil lag i adresse, rekkjefølgje, status, tal på avsnitt, kjeldemerke, tilvisingar eller matematikk, og om eit avsnitt står uomsett. Vert ei norsk setning endra, må den engelske endrast i same revisjon.

`engelsk/apparat.json` gjev dei nummererte notata, ordlista og merkelappane deira på engelsk, engelske innførslar for dei kjeldene som har norske ord, og engelske ord for orda i kvar teikning og for figurtekstane. Byggjaren stoggar òg om eit notat, eit oppslag eller ein figurtekst vantar på engelsk. `python3 -m unittest discover -s tests -p test_translation.py` prøver samsvaret.

## Kjelder, omgrep og teikningar

Skriv `\kjelder{3,8,58}` ved den utsegna det gjeld. Kjelde-ID-ar står ved lag når visningsnummer skiftar. ID 108 er teken ut. Ein dublett kan peike direkte til hovudoppføringa gjennom `aliases`. Alle aktive kjelder skal ha ei tilvising i tekst, merknader eller ordliste. Ei ukjend eller ubrukt kjelde stoggar bygginga. Merknader til proposisjonar vert knytte til nummeret i `kjelder.json`.

Ordlista forklarer innlånte fagomgrep og tilhøvet mellom tydingar i fleire fag. Kvar oppføring har ei unik `id`, eit `term`, ein `definition`, og `propositions` og `sources` der dei trengst. Felta `symbol`, `fields` og `connection` kan utfylle oppføringa. Skil mellom eit bilete og ei presis fagleg tyding.

I `figurar.json` vel `after` adresse og `file` biletfil. Skriv `alt` slik at ein kan følgje teikninga utan å sjå henne. `caption` er valfri synleg tekst. Standardbreidda er tekstkolonnen. `printWidth` med verdien `wide` gjev 101 mm. Nettlesaren nyttar SVG direkte. CairoSVG lagar vektor-PDF av SVG-filene for trykk. Skrifta på teikningane ligg i kvar SVG-fil, og `scripts/teikn/` har koden som teiknar dei. Berre aktive teikningar vert med i denne utgåva.

## Bygg frå arbeidsmappa

Bruk Python 3.12 eller nyare, GNU Make, Node.js, Pandoc og XeLaTeX. Frå `traktat/` i den fulle arbeidsmappa kan ein køyre følgjande.

```sh
python3 -m pip install -r requirements-build.txt
make all
make check-generated
```

På Ubuntu trengst mellom anna `texlive-xetex`, `texlive-latex-extra`, `texlive-lang-european`, `texlive-fonts-recommended`, `fonts-dejavu-core`, `poppler-utils`, `libcairo2` og `pandoc`. Fontane for bokteksten er EB Garamond 08 og 12. Formlane er sette i Garamond-Math. Versjon, opphav og SIL Open Font License ligg under `layout/fonts/` og i LaTeX-pakka.

| Kommando | Kva han gjer |
| --- | --- |
| `make check` | Kontrollerer manuset, kjelder, historiske prøver, reknedøme, oppsett og lesarkode. |
| `make pdf` | Byggjer traktaten, merknadene, dei engelske bøkene, parallellutgåva, den portable LaTeX-pakka og utskriftsmanifestet. |
| `make web` | Set nettutgåva frå den kontrollerte PDF-utgåva. |
| `make check-generated` | Kontrollerer dei ferdige filene mot kjelder, oppsett og byggjarar. |
| `make clean` | Fjernar mellombelse byggjefiler og nettbyggjet. Dei registrerte filene i `pdf/` vert ståande. |

`make all` køyrer kjeldeprøvene og byggjer trykk og nett. Lean-kontrollen er eit eige steg. Han krev den fastsette versjonen av Mathlib, og ein kan køyre han uavhengig av XeLaTeX. Etter ei endring i manuset må me ta ein ny kontroll før me byggjer provregisteret.

```sh
cd lean
python3 -B -m unittest -v test_audit
python3 -B audit.py
python3 -B register.py
```

## Filer etter bygging

| Fil | Rolle |
| --- | --- |
| `pdf/formlaere.pdf` | Traktaten, sett i 125 × 200 mm. |
| `pdf/merknader.pdf` | Det andre skriftet. Same PDF ligg i LaTeX-pakka. |
| `pdf/formlaere-samla.pdf` | Begge skrifta i éi fil. |
| `pdf/formlaere-en.pdf` | Traktaten på engelsk, i same form som den norske. |
| `pdf/formlaere-en-notes.pdf` | Heile merknadsheftet på engelsk. |
| `pdf/formlaere-en-samla.pdf` | Begge dei engelske skrifta i éi fil. |
| `pdf/formlaere-parallell.pdf` | Norsk til venstre, engelsk til høgre, same adresse i same høgd. |
| `pdf/formlaere-latex.zip` | LaTeX-filene til alle fem bøkene, merknads-PDF, aktive teikningar, fontar og handredigerte kjeldefiler i `source/`. |
| `pdf/release.json` | Kjeldeavtrykk, kontrolltal og avtrykk av utskriftsfilene. |
| `build/document.json` | Felles validert dokument med MathML frå dei same formlane som i boka. |
| `nettstad/dist/` | Nettutgåva, på norsk og på engelsk under `/en/`. Nummeret til ein proposisjon opnar det merknadene har om han. |
| `lean/build/kontroll.json` | Resultat frå ny gjennomgang av dei formelle deklarasjonane. |
| `lean/build/Provregister.html` | Søkbar utgåve med oppslag for kvar adresse og kvar namngjeven sats. |

Den portable LaTeX-pakka kan kompilerast i ei eiga mappe. Bilete og fontar ligg klare i pakka. Køyr XeLaTeX to gonger for kvart skrift.

```sh
for book in formlaere merknader formlaere-en formlaere-en-notes formlaere-parallell
do
  xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error "$book.tex"
  xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error "$book.tex"
done
```

## Utgåver

Utskriftsfilene i `pdf/` og kjeldene som høyrer til dei, skal inn i same lokale revisjon. Byggjarane kontrollerer at kjeldene står i ro under bygging. Tidlegare trykkfiler vert liggjande til heile det nye settet er klart. Nettbyggjet nyttar det kontrollerte MathML-innhaldet frå LaTeX-pakka. Ingen av dei lokale kommandoane publiserer teksten.

`archive/2026-11-01/` ligg fast som migreringsgrunnlag for tidlegare utgåver. Dei eldre lesarane for korttekstar kan framleis prøvast mot historiske data. Dei er utelatne i den samanhengande utgåva. Dei to stolsidene, `/stol-db/` og `/stolen-i-profil/`, ligg framleis på nettstaden. Dei er ikkje ein del av utgåva, og framsida lenkjer ikkje til dei. Detaljar om førre tekstgrunnlag finst i `endringsnotat-2026-11-11.md`. Arbeidsutgåva frå 20. desember er omtalt i `endringsnotat-2026-12-20.md`, kortinga, traktatforma, føreordet, etterordet og den engelske utgåva i `endringsnotat-2026-12-23.md`, og dei to siste omarbeidingane i `endringsnotat-2026-12-31.md` og `endringsnotat-2027-01-01.md`.

