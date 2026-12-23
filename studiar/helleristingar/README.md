# Helleristingar

Prøvene på skipa i nordisk bergkunst. Data og atlas ligg i [petroglyf.iverfinne.no](https://github.com/lukketsvane/petroglyf.iverfinne.no) (`website/atlas/`, `database/`).

| Mappe | Innhald |
| --- | --- |
| `a-snakke-om-form/` | Piloten *Å snakke om form* (PDF) og LaTeX-kjelda. `kjelde/` byggjer åleine med `xelatex` tre gonger. |
| `analyse/` | Analysen bak piloten: notatbok, skript og resultat frå runde 1 og 2. |
| `utforskingar/` | *Fem utforskingar* (U1–U5): PDF, plater, resultat og `kode/`. |
| `utforskingar/hender/` | *For like til å vere kopiar av kopiar*: registratorprøva. `kode/bygg_hender.py` byggjer PDF-en. |
| `utforskingar/levin/` | *Det Levin ville ha gjort*, med den avgjerande prøva (kap. 9–10, `d1_*`, `d2_*`). |
| `ein-regel-tre-tal/` | *Form comes first* (på engelsk): kva dei som hogg og måla, heldt fast på, og kva dei slepte, i åtti tusen figurar på berg. PDF, `kjelde/`, dei sju førehandsregistreringane, `resultat/` og `kode/`. |

## Køyre koden

Skripta les atlaset frå petroglyf-repoet. Set stiane med miljøvariablar:

```
ATLAS=/sti/til/petroglyf.iverfinne.no/website/atlas
STOY=/sti/til/petroglyf.iverfinne.no/database/research/helleristingar-som-sinn/stoy-fjerna.json
UT=/sti/til/ut
FONTAR=/sti/til/crimson-pro
```

Rekkjefølgje for *Fem utforskingar*: `kode/e0_skip.py`, så `u1`–`u5`, så `bygg_atlas.py`. `hender/kode/` treng `felles.py` og `e0_skip.py` frå `utforskingar/kode/`, og `d1_annan_baat.py` og `l_modell.py` frå `levin/kode/`.

### *Form comes first*

Kopier `ein-regel-tre-tal/kode/` til ei tom mappe under namnet `work`, og køyr `bash work/alt.sh` frå mappa over. Då kjem tala og figurane i artikkelen på nytt. Rekn med nokre timar på fire kjernar. Python treng `numpy`, `scipy`, `pandas`, `pyarrow`, `numba`, `joblib`, `opencv-python-headless`, `scikit-image`, `scikit-learn`, `shapely`, `matplotlib`, `pymupdf`, `fonttools`, `brotli` og `resvg_py`, og `osmium` til husa.

- Skripta ventar dei to repoa i `/home/user/`. Ligg dei ein annan stad, køyr fyrst `sed -i 's#/home/user/#/sti/til/#' work/*.py`.
- Samanlikningane og kartet treng tre mapper til ved sida av `work/`. `ext/quickdraw/` og `ext/phylopic/` lagar du tomme, og fyller med `qd_get.py`, `phylo.py`, `phylo2.py` og `phylo_plant.py`. I `icons/` ligg seks pakkar med ikon og ei skrift med hieroglyfar frå npm, og `signs.py` seier kva dei heiter. `atlas/` er npm-pakken `world-atlas` 2.0.2, utpakka.
- Tala kjem i `work/`, bileta i `work/figs/` og `deep/*/figs/`, og listene i `resultat/` til slutt, i `lists/`.
- `former.csv.gz` seier korleis kvar figur er lesen, og `lesingar.csv` kva dei tre som såg etter namna, svara. Identifikatorane er dei same som i Petroglyf-databasen. Kva figur som er teikna kvar, står i skripta `fig_*.py`.
- `kode/deep/` er prøvene på bergflatene (kapittel 9 til 14) og bileta til kapittel 9 til 15. Berga er delte i to med lodd. `bash deep/all_tests.sh 0` og `1` køyrer dei 22 spådomane på kvar halvdel, og `deep/<emne>/both.py` reknar begge i lag. Utskriftene står i `resultat/sjuande.txt` og `resultat/begge-halvdelar.txt`.
- Tre lister er til å rette databasen med. `prent.csv` er 353 bokstavar og tal frå trykte sider som er førte som ristingar. `doble.csv` er 329 par av figurar som ser ut til å vere den same ristinga, frå den eine halvdelen av berga. `doble-teikningar.csv` er dei 491 teikningane som er førte inn to gonger.
- `hus-prova.txt` er utskrifta frå den eine køyringa på dei 42 byane i den sjette førehandsregistreringa, og `hus.csv.gz` seier korleis kvar bygningsplan er lesen. Omrissa er frå OpenStreetMap: © OpenStreetMap contributors, ODbL 1.0.
