# Helleristingar

Prøvene på skipa i nordisk bergkunst. Data og atlas ligg i [petroglyf.iverfinne.no](https://github.com/lukketsvane/petroglyf.iverfinne.no) (`website/atlas/`, `database/`).

| Mappe | Innhald |
| --- | --- |
| `a-snakke-om-form/` | Piloten *Å snakke om form* (PDF) og LaTeX-kjelda. `kjelde/` byggjer åleine med `xelatex` tre gonger. |
| `analyse/` | Analysen bak piloten: notatbok, skript og resultat frå runde 1 og 2. |
| `utforskingar/` | *Fem utforskingar* (U1–U5): PDF, plater, resultat og `kode/`. |
| `utforskingar/hender/` | *For like til å vere kopiar av kopiar*: registratorprøva. `kode/bygg_hender.py` byggjer PDF-en. |
| `utforskingar/levin/` | *Det Levin ville ha gjort*, med den avgjerande prøva (kap. 9–10, `d1_*`, `d2_*`). |
| `ein-regel-tre-tal/` | *Form comes first* (på engelsk): kvifor dei same figurane står på berg over heile jorda. `form-comes-first.pdf` er artikkelen på 84 sider, og `form-comes-first-long.pdf` er den lange utgåva på 156 sider, som er provet. Med `kjelde/`, dei elleve førehandsregistreringane, `resultat/` og `kode/`. |
| `666-er-ei-geit/` | *666 is a goat* (på engelsk): kvart heiltal er ei teikning, og mange av dei står på berg. `666-is-a-goat.pdf` er heftet på 24 sider. Med `side/`, der ein skriv inn eit tal og ser teikninga og ristingane, `resultat/` og `kode/`. |

## Køyre koden

Skripta les atlaset frå petroglyf-repoet. Set stiane med miljøvariablar:

```
ATLAS=/sti/til/petroglyf.iverfinne.no/website/atlas
STOY=/sti/til/petroglyf.iverfinne.no/database/research/helleristingar-som-sinn/stoy-fjerna.json
UT=/sti/til/ut
FONTAR=/sti/til/crimson-pro
```

Rekkjefølgje for *Fem utforskingar*: `kode/e0_skip.py`, så `u1`–`u5`, så `bygg_atlas.py`. `hender/kode/` treng `felles.py` og `e0_skip.py` frå `utforskingar/kode/`, og `d1_annan_baat.py` og `l_modell.py` frå `levin/kode/`.

### *666 is a goat*

Regelen er frå 1968 (David Matula). Ein prikk er 1. Teikningar som møtest i eitt punkt, blir gonga. Ei teikning som heng på ein strek, blir primtalet med det nummeret. Då er kvart heiltal nøyaktig éi teikning av strekar som aldri lukkar seg.

`python kode/tal.py` reknar etter kvart tal i heftet ut frå tabellane i `resultat/`. Det tek nokre sekund, og `numpy` og `pandas` er nok.

| `resultat/` | |
| --- | --- |
| `figurar.csv.gz` | Dei 26 293 figurane i det store settet: teikninga som parentesar, det lågaste talet ho har, og kor mange av dei 28 måtane å telje på som gav henne. |
| `trykte.csv` | Dei figurane som står med tal i heftet, og på kva side. |
| `lesingar.csv`, `reglar.txt` | Svara frå dei to lesarane, runde for runde, og reglane dei fekk. Lesarane er språkmodellar som ser på biletet og ikkje får vite kva programmet har talt. |
| `lengder.csv.gz` | Kvar lem og kvar strek for seg: lengda målt i si eiga breidd, og talet på knekkar. |
| `geiter.csv` | Dei 3 704 geitene som er talde på omrisset, og kva line som er eit horn. |
| `samla.csv`, `to-gonger.csv` | Kor mange av avteikningane som lukkar ein ring, og dei ristingane som er teikna av to gonger. |

Heile heftet kan lagast på nytt. Legg `kode/` og `resultat/` i ei tom mappe, og `ein-regel-tre-tal/kode/` ved sida av under namnet `work`. Køyr dei første stega i `work/alt.sh` (`paths`, `meta`, `arch`, `poly_all`, `final`, `load` og `names`), og så `bash kode/alt.sh`. Det treng dei same pakkane som *Form comes first*, `node` med `playwright`, og skrifta Inter 4 som `.otf` (`FONT=/sti/til/inter`). `side/` må opnast gjennom ein tenar, til dømes `python -m http.server`. Radnummera i `side/data/` og i skripta er radene i atlaset i `9974139ac` i petroglyf-repoet.

### *Form comes first*

Kopier `ein-regel-tre-tal/kode/` til ei tom mappe under namnet `work`, og køyr `bash work/alt.sh` frå mappa over. Då kjem tala og figurane i den lange utgåva på nytt. Etterpå lagar `bash work/kort/kort.sh` platene og tala i artikkelen på 84 sider. Rekn med nokre timar på fire kjernar. Python treng `numpy`, `scipy`, `pandas`, `pyarrow`, `numba`, `joblib`, `opencv-python-headless`, `scikit-image`, `scikit-learn`, `shapely`, `matplotlib`, `pymupdf`, `fonttools`, `brotli`, `pypdf` og `resvg_py`, og dessutan `osmium` til husa og `onnxruntime` til stolane.

- Skripta ventar dei to repoa i `/home/user/`. Ligg dei ein annan stad, køyr fyrst `sed -i 's#/home/user/#/sti/til/#' work/*.py`.
- Samanlikningane og kartet treng tre mapper til ved sida av `work/`. `ext/quickdraw/` og `ext/phylopic/` lagar du tomme, og fyller med `qd_get.py`, `phylo.py`, `phylo2.py` og `phylo_plant.py`. I `icons/` ligg seks pakkar med ikon og ei skrift med hieroglyfar frå npm, og `signs.py` seier kva dei heiter. `atlas/` er npm-pakken `world-atlas` 2.0.2, utpakka.
- Tala kjem i `work/`, bileta i `work/figs/` og `deep/*/figs/`, og listene i `resultat/` til slutt, i `lists/`.
- `former.csv.gz` seier korleis kvar figur er lesen, og `lesingar.csv` kva dei tre som såg etter namna, svara. Identifikatorane er dei same som i Petroglyf-databasen. Kva figur som er teikna kvar, står i skripta `fig_*.py`.
- `kode/deep/` er prøvene på bergflatene. Berga er delte i to med lodd. `bash deep/all_tests.sh 0` og `1` køyrer dei 22 spådomane i den sjuande runden på kvar halvdel, `deep/reach/test.py 0` og `1` dei 16 i den åttande, om kor langt ein likskap rekk, og `deep/<emne>/both.py` reknar begge i lag. Utskriftene står i `resultat/sjuande.txt`, `resultat/attande.txt` og `resultat/begge-halvdelar.txt`, og tala frå den åttande runden i `reach0.json`, `reach1.json` og `reachboth.json`. Kartet over Norden treng i tillegg den finare kystlina frå `world-atlas`, som `ext/atlas50/land-50m.json`. Det grå på dei fire heile bergflatene er det som står på teikninga og ikkje i databasen. `deep/rocks/rest.py` har trekt det ut av teikningane i Svenskt Hällristnings Forsknings Arkiv, og `rest.json` er resultatet.
- Stolane i den niande runden er frå seks museum. `kode/chairs9/harvest.py` spør etter namn og årstal, `fetch.py` hentar fotografia, `cutall.py` klipper ut stolane med `isnet-general-use.onnx` frå `rembg`, som skal ligge som `ext/museum/model/isnet.onnx`, og `read9.py` les dei éin gong. `niande.txt` er utskrifta frå den lesinga, og `stolar.csv` seier korleis kvar stol er lesen, i begge setta. Fotografia ligg ikkje her. `lesingar-73.csv` er namneprøva av dei 73 jegerane og krigarane som var gløymde.
- Den tiande runden spør om figuren er teikna som ein strek eller som ein kropp, og den ellevte kva strek som kom først på ein skjerm. `kode/kort/g12/line_body.py` måler breidda, `line_open.py doubt` og `screen.py 180 300` er dei to prøvene, og utskriftene står i `tiande.txt` og `ellevte.txt`.
- Tre lister er til å rette databasen med. `prent.csv` er 353 bokstavar og tal frå trykte sider som er førte som ristingar. `doble.csv` er 329 par av figurar som ser ut til å vere den same ristinga, frå den eine halvdelen av berga. `doble-teikningar.csv` er dei 491 teikningane som er førte inn to gonger. Då platene vart lesne for trykking, kom det fram 25 restar av prent til blant dei klåre figurane. Dei står i `OUT` og `MORE` i `kode/kort/v11/cache.py`, saman med to ekte ristingar som berre ikkje er teikna, `manp2-t033-15` og `sc3-p094-01`. Éin av dei 25, `chuk09-p010-01`, er ein ekte figur i ei trykt ramme og bør skjerast ut på nytt. Alle dei 24 teikningane frå `alp-a15_grevo-p026` er bitar av eit moderne kart.
- `hus-prova.txt` er utskrifta frå den eine køyringa på dei 42 byane i den sjette førehandsregistreringa, og `hus.csv.gz` seier korleis kvar bygningsplan er lesen. Omrissa er frå OpenStreetMap: © OpenStreetMap contributors, ODbL 1.0.
