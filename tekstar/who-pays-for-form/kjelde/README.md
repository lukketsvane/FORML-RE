# Who pays for form? Source

Built with XeLaTeX in the house style of *Ei armlengd og tre hundre år* (`bokstil-en.tex` is that paper's `bokstil.tex`, set for English).

- `paper.md`: the manuscript text exported from the Doc.
- `build.py`: turns `paper.md` into `body.tex` (math, lists, tables, captions, plates).
- `main2.tex`: title page, contents and body; run `xelatex main2.tex` three times.
- `figs_orig/`: figures as drawn; `svart_ink.py figs_orig figs plate_tiles:pale=white` turns them into black ink in `figs/`.
- `fonts_full/`: Crimson Pro (SIL Open Font License).
- `experiments/`: the experiments and the fourteen plates (sections 5.4 to 5.10, 6.1 and 7.4 to 7.7); see its README and appendix B.
- `\Plate[h]{file}{n}{caption}` in `main2.tex` takes an optional height as a share of the text height.

## Revision 14 December 2026

The thesis is turned round to follow the treatise of 14 December 2026: FORMLÆRE rejects nothing in Levin's model, carries it over to made things and expects a residual. A residual of zero in test after test now counts against the claim of ingression. Changed: abstract (here and in `main2.tex`), sections 1 ("What changed" is new), 2, 3.6, 4 (Table 2, P5), the heading and one sentence of 5.5, 6.1, 6.2 (a note on the P5 row of Table 3, which is kept as registered), 7, 7.3, 7.9 ("A joint test"), 8, 9 and the reference Finne 2026a. No experiment, number or plate is changed. Figure 4e has new words: `figs_p5/concept4_tests_p5.tex` lays them over the drawing of 5 December (`figs_p5/concept4_tests.v4.pdf`), and the result is copied to `figs/` and `figs_orig/`. The script that made the edits is `rewrite_2026-12-14.py`.
