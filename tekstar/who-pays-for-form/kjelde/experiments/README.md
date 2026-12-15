# Experiments behind the plates

Run from this folder with Python 3 (numpy, matplotlib, scipy, pillow). Each `e*.py` runs one experiment and writes
its numbers to a `.json` beside it; each `p_*.py` draws one plate into `plates/` from those results. Appendix B of
the paper lists every experiment, including those that live in the supplement's notebook.

- `tw.py`: the tile world of section 5.1 (copied from the supplement's notebook) and the black-ink drawing helpers.
- `ledger.py`: the strata ledger test of section 5.8 (copied from the notebook).
- `e3_maps.py`, `p_cone.py`: section 5.4, the light cone each starting form needs, and bundles of 60 runs (Plate 2).
- `e8_ring.py`, `p_ring.py`: section 5.5, the ring of 24 makers in the tile world (Plate 3).
- `p_isotype.py`: section 5.6, who pays for form counted in glyphs (Plate 4).
- `p_ingression.py`: section 5.8, corpora with a planted tilt and the two-tool rule's power (Plate 5).
- `e10_adjacent.py`, `p_adjacent.py`: section 5.9, the occupied set grows by adjacency (Plate 6).
- `p_atlas.py`: section 5.10, exact distributions over selection strength and care, and the tools' gap (Plate 7).
- `p_petro.py`: section 6.1, the Petroglyf outlines on their silhouette map. Needs a clone of
  github.com/lukketsvane/petroglyf.iverfinne.no; pass its `website/atlas` folder as the argument (Plate 8).
- `e9_dryrun.py`, `p_dryrun.py`: section 7.4, the dry run of the decisive test and the amended rule 3 (Plate 10).
- `e11_workshop.py`, `p_workshop.py`: section 7.5, the tool swap in a workshop of 32 makers over 240 generations (Plate 11).
- `e14_tradition.py`, `p_tradition.py`: section 7.5, tradition booked from tool marks (Plate 12).
- `e12_robust.py`, `e12c.py`, `p_robust.py`: section 7.6, the amended rule in 72 variant worlds and over corpus size
  and measurement error (Plate 13). Run `e12c.py` after `e12_robust.py`; it adds to `e12.json`.
- `e13_chains.py`, `e13b.py`, `p_chains.py`: section 7.7, forms made in chains, design effect and jackknife over chains
  (Plate 14). Run `e13b.py` after `e13_chains.py`; it adds to `e13.json`.
- `f_protocol.py`: Figure 12, the registered protocol as amended.

Order: `python3 e3_maps.py; python3 e8_ring.py; python3 e9_dryrun.py; python3 e10_adjacent.py; python3 e11_workshop.py;
python3 e12_robust.py; python3 e12c.py; python3 e13_chains.py; python3 e13b.py; python3 e14_tradition.py`, then the `p_*.py` scripts. Fonts are read from `../fonts_full`.
