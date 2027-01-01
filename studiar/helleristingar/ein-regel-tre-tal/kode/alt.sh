#!/bin/bash
# The whole paper from the vector files, in order. Run from the folder that holds work/: bash work/alt.sh
# "bash work/alt.sh later" skips reading the tracings. The houses come last and need the city extracts (see there).
# Outside data: ext/quickdraw/*.ndjson (qd_get.py), ext/phylopic/ (phylo.py, phylo2.py, phylo_plant.py), icons/ (signs.py),
# atlas/package/land-110m.json and ext/atlas50/land-50m.json (npm world-atlas 2.0.2).
# The numbers lie in resultat/ under the names used here, but for three: strokes0.json is work/strict_seen.json, strokes1.json is work/strict2.json
# and triangle_catalogue.json is work/old_names/triangle.json. The lists are made last, in lists/.
set -e; PY=${PY:-python}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p work/g work/figs work/names work/old_names palladio
run(){ local s=$SECONDS n; n=$(echo "$*" | tr ' /,' '___'); "$PY" -W ignore "work/$1.py" "${@:2}" > "work/g/$n.log" 2>&1 || { echo "FAILED $*"; return 1; }; echo "$((SECONDS-s)) s  $*"; }
each(){ local p=(); for x in "$@"; do run $x & p+=($!); [ ${#p[@]} -lt 4 ] || { wait "${p[0]}"; p=("${p[@]:1}"); }; done; for x in "${p[@]}"; do wait "$x"; done; }
if [ "$1" != later ]; then
# the tracings, read
run paths; run meta; run arch; run poly_all; each "final 0 4" "final 1 4" "final 2 4" "final 3 4"; run load
fi
# sketches, bodies, blots, signs, read in the same way
run others organisms 4; run others sketch 4 60; run others fresh 4 60 180 fresh1; run rehearsal; run others random 4; run fresh2 60 120 4
run choice 0 60 work/o_choice.pkl work/o_sketch.parquet; run choice2 0 60 work/o_clear0.pkl work/o_sketch.parquet; run choice2 60 120 work/o_clear1.pkl work/o_new.parquet
run signs maki temaki health emoji; run moreblobs 700 4
# the sealed predictions, on the catalogue's own names
run limbs; run confirm 0; run confirm 1; run occupy
run again_test work/o_choice.pkl work/o_sketch.parquet work/again0.json; run again_test work/o_new_steps.pkl work/o_new.parquet work/again1.json
run strict_test work/o_clear0.pkl,work/o_clear1.pkl 4; run strict_test new 4; run fourth open; run signs_run maki,temaki,health,emoji; run signs_run open
# the names, read by eye: letters in work/names/readings.json and third.json
run names_sheets; run names_read; run names_third; run names
# the results
run openothers; run mirror signs; run sixth 4; run crowd4 3000 4; run rework
each opening zeros near2 pooled clearsteps180 lags_all bits roads recut copying dist solid clearfacts discs points strangers doubts accent_doubts real_goats sixth_sum pick_strokes look60 villas2 provisos
run triangle; run triangle --catalogue; run region; run triangle_check; run tosses
# later analyses: how every figure is paired, with and without mirrors
run weight; run a2_load; run a3_map; run merged
# drawings with a known weight, read like the figures. Every seed makes as many drawings as in the paper, where a clock had stopped it
run drawn 0 939 0.111,0.333,1,3,8; b=1; for n in 1075 1102 892 1240 1236 1158 1247 1094 1167 1076 1204 1053; do run drawn $b $n 0,0.05,0.111,0.2,0.333,0.5,0.75,1,1.75,3,8; b=$((b+1)); done
b=0; for n in 376 681 431 639 551 662 779 594 464 448 439 526 710 565 523 593 585 541 494 661 863; do run a7_more $b $n; b=$((b+1)); done; run a11_zero; run openw; run table2 work/table2.tex
each "thrown 0 3" "thrown 1 3" "thrown 2 3"
each a5_price a19_luck a8_rub a9_whim a13_merged a21_rubrock a26_clean
# what a pair weighs, kind by kind, place by place, limb by limb
run fit1; each "fit2 clear" "fit3 clear" two "trend2 clear" six_and_long reader4
run names_check; run a6_chair_thick; run a6_sheets mammal; run a6_sheets other; run a6_hist0; run a6_hist1; each a6_chairs a6_pairs beta goat_flocks place2 goatcut equalbreadth fouraccents syunik sypeople notgoat
run named; each answer people2 inside_book late late2 late3 broad broad2 broad3 eleven tracers labels
# stringing, mirrors, order of joints
each joints joints2 mirrors strung strung2 mirrorkind strung_power strung_check strung_kinds found8 joint_questions
run room; each room2 sets6
# every inch alike
run room_len; run room_kinds; for r in stretch inch; do each "room_thrown $r 0 900" "room_thrown $r 1 900" "room_thrown $r 2 900"; done
# what a shared form is worth
run prep; each r6 r7 r11 r12 r16 r20 r22
# smaller checks
run truth_thrown; each repeat painted_six syunik_people solid_weight goat_breadth syunik_rows goat_books brandberg_people broad_solid broad_solid2
run doubles; run doubles_weight
# the pictures
each fig_cover "fig_ends front back" fig_runner fig_ways fig_wait fig_shells fig_rivers fig_card fig_twelve fig_clear fig_where fig_delta
each fig_mirrors fig_nobody "fig_size" fig_atlas fig_six fig_heaps fig_places fig_globe fig_strung fig_cost fig_roads "fig_whims 5"
each fig_rub fig_chain fig_flocks fig_alive fig_broad fig_hand2 fig_later fig_worth fig_field fig_answer fig_ladder fig_eleven
each fig_unseen fig_plate "fig_last 18" fig_heads
# The rocks (sections 9 to 15). The folder deep/ goes beside work/. First the 22 predictions on each half of the rocks, then both halves together, then the pictures.
# deep/size/test.py stands as registered: it stops at 700 pairs, or after 150 seconds. In every run here it came to 700.
[ -d deep ] || cp -r work/deep deep; mkdir -p tmp; cp -n work/kinds_more.json tmp/ 2>/dev/null || true
look(){ local s=$SECONDS k=$1 f=$2; shift 2; mkdir -p "deep/$k/figs" deep/log; "$PY" -W ignore "deep/$k/$f.py" "$@" > "deep/log/$k-$f$1.txt" 2>&1 && echo "$((SECONDS-s)) s  $k/$f $*" || echo "FAILED $k/$f $*"; }
run atlas_more 4; look goats extract; export PY; bash deep/all_tests.sh 0; bash deep/all_tests.sh 1
for k in ships goats people size twins places rings; do look $k both; done; look ships turn; look people body2; look people an6; look people an7; look twins likeness 0; look twins walk; look size equal_both 0; look size equal_both 1; look print detect
# deep/rocks/rest.json holds what the archive's own drawings of four rocks show and the database leaves out, printed in grey. deep/rocks/rest.py traced it from the drawings at the Swedish Rock Art Research Archives.
for n in 1 8 9; do look rocks pages $n; done; look rocks fig_blown; look rocks fig_fleet_black; look ships thrown; look ships fleet
look goats fig_cloud_both; look goats fig_backs_black; look goats fig_meet; look people fig_mirror; look people fig_sixth; look people fig_wave_black
look size fig_pairs; look size fig_line; look size fig_which; look rings fig_both; look rings fig_wheels_black
look places fig_edge; look places fig_rocks; look places plates both; look twins fig_twins; look twins fig_walk
# How far a likeness reaches (sections 1 and 14 to 17, and where a likeness of form comes from in section 20). First the 16 predictions on each half of the rocks, then both halves together, then the pictures.
# out0.json, out1.json and outboth.json hold the numbers. The map of the North needs the finer coastline, ext/atlas50/land-50m.json (npm world-atlas 2.0.2, land-50m.json).
# What stands on the way from Tanum and on the map was sorted by eye: road_eye.csv and north_eye.csv (o a figure, b a boat, x struck out).
look reach test 0; look reach test 1; look reach both; for k in hand eye beside heart join; do look reach both $k; done; look reach layers; look reach doubts; look reach fig_north lots
look reach fig_four; look reach fig_ruler both; look reach fig_strips; look reach fig_earth; look reach fig_parts; look reach fig_pairs; look reach fig_road; look reach fig_north; look reach fig_made
mkdir -p tmp/look; run kinds_cand 0 14; run kinds_cand 14 28; run kinds_cand 28 42; each rings_black wheels_black strung0; each fig_kinds fig_ratios fig_held
# The houses. These need the city extracts from OpenStreetMap, which are not in the repository:
# copy work/city_lists/*.txt to city/, fetch the extracts with work/get.sh, then
#   bash work/get.sh open.txt && $PY work/city.py 4 $(cat city/open.txt) > city/read_open.log     (54 cities, about two hours)
mkdir -p city; cp -n work/city_lists/*.txt city/
if [ -d city/read ]; then
run houses; run houses city/unseen.txt; run house_facts sealed; run house_twins seen; run house_twins sealed
run house_once; run house_string; run house_mirrors sealed
run fig_blocks sealed; run fig_plans sealed; run fig_one sealed; run fig_town
fi
run lists
