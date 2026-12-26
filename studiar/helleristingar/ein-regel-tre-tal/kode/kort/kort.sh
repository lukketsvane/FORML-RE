#!/bin/bash
# The plates and the numbers of the short paper. Run after alt.sh, from the folder above work/:   bash work/kort/kort.sh
# The plates of the long edition that the short one uses again (heads, last, blown, backs, runner_end) are made by alt.sh. Six, chain, twins and walk are drawn again by g12/again.py.
cd "$(dirname "$0")/../.." || exit 1; PY=${PY:-python3}
for d in v11 v12 g11 g12; do cp -rn work/kort/$d .; done
mkdir -p g12/names73 g12/line10 v11/figs v11/look v11/level v11/free/tmp v12/skill/look v12/marks/try v12/travel g12/new g12/figs g12/look
run(){ local s=$SECONDS f=$1; shift; local n=$(basename "$f" .py)$(echo "$*" | tr ' /' '__'); mkdir -p kort_log; "$PY" -W ignore "$f" "$@" > "kort_log/$n.txt" 2>&1 < /dev/null && echo "$((SECONDS-s)) s  $f $*" || echo "FAILED $f $*"; }
# the clear figures with six to twelve limbs, whose names stand, and their outlines
run v11/core.py; run v11/cache.py; run v11/six.py
# how many times broader the body is than a limb, for every figure with six to twelve limbs, clear or not
for a in 0 1 2 3; do run g12/line_body.py $a 4 & done; wait
# the crowds of the troughs are packed, each in two minutes or so. The packing stops by the clock, so the figures lie a little differently each time; the heights and the numbers are the same
for k in people goats ships; do run v11/level.py pack $k 60 page; done; for k in people ships; do run v11/level.py pack $k 55 cover; done
run v11/free/free_wheel.py
# the plates, in the order of the pages
run v11/level.py cover; run v11/pencil.py; run v12/travel/four.py; run v12/travel/earth.py; run v12/skill/seven_new.py g12/new/seven.pdf; run v11/ways2.py; run v11/wheel.py
run v11/reasons.py bare; run v11/reasons.py line; run v11/shell.py; run v11/table.py; run v11/steps.py; run v11/coast_nobody.py; run v11/coast.py; run v11/cont_one.py; run v11/odd.py
run v12/travel/eight.py; run v11/level.py page; run v12/marks/globe.py g12/new/globe; run g12/everything.py; run v12/marks/one_table1.py g12/new/one; run g12/two_goats.py; run g12/stroke_plate.py; run g12/stroke_kinds.py; run v12/skill/sixth_draw.py g12/new/sixth.pdf; run v12/travel/strung.py
run v11/long.py; run g12/wave.py; run v12/travel/rings.py; run v11/reasons.py flocks; run v11/plan.py; run v12/marks/eightyfive.py g12/new/eightyfive; run g12/wheels_mend.py; run g12/thin.py g12/new/wheels.pdf g12/new/wheels_thin.pdf; run g12/palladio.py; run v12/skill/field_draw.py g12/new/field.pdf alt
for f in work/fig_six.py work/fig_chain.py deep/twins/fig_twins.py deep/twins/fig_walk.py; do run g12/again.py $f; done
# the numbers of the text
for f in g11/facts*.py v11/cont.py g12/usual.py g12/other_fair.py v12/skill/sixth_facts.py v12/skill/card_luck.py g12/facts9.py g12/facts10.py g12/fair.py g12/table_check.py g12/eight_check.py g12/steps7.py g12/doubt_pull.py g12/limits_off_rock.py g12/names73_read.py g12/weather.py g12/books.py g12/thirds.py g12/twice.py g12/twice2.py g12/twice3.py g12/half.py g12/table_held.py; do run $f; done
# the stroke: the clear figures, the ones with a joint in doubt (round ten), the kinds, the rows of Table 1, the three things that did not fit the plan, breadth and thickness
for f in "g12/line_open.py clear" "g12/line_open.py doubt" g12/stroke_names.py g12/table_new.py g12/stroke_three.py g12/stroke_thick.py g12/stroke_open.py g12/small_numbers.py; do run $f; done
# strokes given a body and read again; the order of cutting at Aspeberget (resultat/rework.json as work/rework.json)
for a in 0 1 2 3; do run g12/stroke_fat.py $a 4 & done; wait; run g12/stroke_fat.py read; [ -f work/rework.json ] && run g12/stone_order.py
# living things in outline, and the sketches from a screen: 1 to 60 of each word, seen first, and 181 to 300, read once in round eleven. They need ext/phylopic and ext/quickdraw (see alt.sh)
[ -d ext/phylopic ] && run g12/line_living.py; [ -d ext/quickdraw ] && { run g12/screen.py 0 60; run g12/screen.py 180 300; }
# the chairs. They need the photographs, which are not in the repository: work/chairs9/harvest.py asks the six museums for titles and years, fetch.py takes the photographs, cutall.py cuts the chairs out, read9.py reads them
[ -f work/chairs9.pkl ] && for f in g12/chair_years.py g12/chair_years2.py g12/chairs9_more.py g12/chairs_after.py g12/chairs_limbs.py g12/chairs_limits.py g12/chairs_first.py g12/chairs_two.py g12/chairs_times.py g12/table4.py g12/chairs_waves.py g12/chairs_breadth.py work/chairs9/square.py g12/chairs_view.py g12/lists_kort.py; do run $f; done
# the plates are drawn in a grey that is nearly black. For the press they are made full black, wherever they are copied to: python g12/black.py <plates>
echo "done"
