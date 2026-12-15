# Helleristingar

Prøvene på skipa i nordisk bergkunst. Data og atlas ligg i [petroglyf.iverfinne.no](https://github.com/lukketsvane/petroglyf.iverfinne.no) (`website/atlas/`, `database/`).

| Mappe | Innhald |
| --- | --- |
| `a-snakke-om-form/` | Piloten *Å snakke om form* (PDF) og LaTeX-kjelda. `kjelde/` byggjer åleine med `xelatex` tre gonger. |
| `analyse/` | Analysen bak piloten: notatbok, skript og resultat frå runde 1 og 2. |
| `utforskingar/` | *Fem utforskingar* (U1–U5): PDF, plater, resultat og `kode/`. |
| `utforskingar/hender/` | *For like til å vere kopiar av kopiar*: registratorprøva. `kode/bygg_hender.py` byggjer PDF-en. |
| `utforskingar/levin/` | *Det Levin ville ha gjort*, med den avgjerande prøva (kap. 9–10, `d1_*`, `d2_*`). |

## Køyre koden

Skripta les atlaset frå petroglyf-repoet. Set stiane med miljøvariablar:

```
ATLAS=/sti/til/petroglyf.iverfinne.no/website/atlas
STOY=/sti/til/petroglyf.iverfinne.no/database/research/helleristingar-som-sinn/stoy-fjerna.json
UT=/sti/til/ut
FONTAR=/sti/til/crimson-pro
```

Rekkjefølgje for *Fem utforskingar*: `kode/e0_skip.py`, så `u1`–`u5`, så `bygg_atlas.py`. `hender/kode/` treng `felles.py` og `e0_skip.py` frå `utforskingar/kode/`, og `d1_annan_baat.py` og `l_modell.py` frå `levin/kode/`.
