#!/bin/bash
# The whole paper from the vector files, in order. Run from the folder that holds work/ (see the README): bash work/alt.sh
# Needs ext/quickdraw/*.ndjson and ext/phylopic/ (phylo.py, phylo2.py, phylo_plant.py) and icons/ (signs.py).
set -e; PY=${PY:-python}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p work/g work/figs work/names work/old_names palladio
run(){ local s=$SECONDS n; n=$(echo "$*" | tr ' /,' '___'); "$PY" -W ignore "work/$1.py" "${@:2}" > "work/g/$n.log" 2>&1 || { echo "FAILED $*"; return 1; }; echo "$((SECONDS-s)) s  $*"; }
each(){ local p=(); for x in "$@"; do run $x & p+=($!); [ ${#p[@]} -lt 4 ] || { wait "${p[0]}"; p=("${p[@]:1}"); }; done; for x in "${p[@]}"; do wait "$x"; done; }
if [ "$1" != later ]; then
# the tracings, read
run paths; run meta; run arch; run poly_all; each "final 0 4" "final 1 4" "final 2 4" "final 3 4"; run load
fi
# sketches, bodies, blots, signs, read in the same way
run others organisms 4; run others sketch 4 60; run others fresh 4 60 180 fresh1; run others random 4; run fresh2 60 120 4
run choice 0 60 work/o_choice.pkl work/o_sketch.parquet; run choice2 0 60 work/o_clear0.pkl work/o_sketch.parquet; run choice2 60 120 work/o_clear1.pkl work/o_new.parquet
run signs maki temaki health emoji; run moreblobs 700 4
# the sealed predictions, on the catalogue's own names
run limbs; run confirm 0; run confirm 1; run occupy
run again_test work/o_choice.pkl work/o_sketch.parquet work/again0.json; run again_test work/o_new_steps.pkl work/o_new.parquet work/again1.json
run strict_test new 4; run fourth open; run signs_run maki,temaki,health,emoji; run signs_run open
# the names, read by eye: letters in work/names/readings.json and third.json
run names_sheets; run names_read; run names_third; run names
# the results
run openothers; run mirror signs; run sixth 4; run crowd4 3000 4; run rework
each opening zeros near2 pooled clearsteps180 lags_all bits roads recut copying dist solid clearfacts discs points strangers doubts accent_doubts real_goats sixth_sum pick_strokes look60 villas2 provisos
run triangle; run triangle --catalogue; run region; run triangle_check; run table2 work/table2.tex; run tosses
# the figures, and which tracing stands in which
run figurar work/figurar.csv
