#!/bin/bash
# "666 is a goat", from the tracings to the printed pages. Run from the folder that holds kode/ and resultat/: bash kode/alt.sh
# work/ has to lie here too: ../ein-regel-tre-tal/kode/ under the name work, after its own first steps have made work/D.parquet and work/mask256.npy
# (paths, meta, arch, poly_all, final, load and names in work/alt.sh). Pictures and PDF need node with playwright, and the font Inter 4 (fonts-inter).
set -e; PY=${PY:-python}; export FONT=${FONT:-/usr/share/fonts/opentype/inter} OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p tal heft/cache heft/fonts heft/out heft/pages
run(){ "$PY" -W ignore kode/"$@"; }
all(){ local s=$1 n=$2 p=() q; for ((q=0;q<n;q++)); do run "$s" $q $n & p+=($!); done; for q in "${p[@]}"; do wait "$q"; done; }
run kode.py                                            # the drawings of the numbers from 1 to 10,000
all robustall.py 3                                     # every tracing counted in 28 ways
run utval.py; run lesne.py; run alle.py                # the large set, the readers' answers, every drawing with up to twelve lines
all length.py 4                                        # every limb and every line on its own, with length, width and bends
all goats.py 4; all rings.py 4                         # the goats counted on the outline, and how many tracings close a ring
for f in Inter-{Medium,MediumItalic,SemiBold,Bold,ExtraBold} InterDisplay-{Medium,Bold,ExtraBold,Black}; do run otf2ttf.py "$FONT/$f.otf" "heft/fonts/$f.ttf"; done
run book.py                                            # heft/out/666-is-a-goat.pdf
run tabellar.py tal/resultat; run tal.py               # the tables made anew, and every number in the booklet checked against the tables in resultat/
