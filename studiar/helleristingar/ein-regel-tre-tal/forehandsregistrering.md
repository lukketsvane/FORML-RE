# Preregistration: one rule, three numbers

Registered: 2026-12-22T13:02:50Z (UTC), after half 0 was explored and before any result was computed on half 1 at the resolution used here.

## Background
A carved figure is read as a tree: the medial axis of its filled silhouette, with every limb kept that sticks out at least 3.3 % of the length of the figure and at least its own breadth. Two figures have the same form when one tree can be bent and stretched into the other. k is the number of limb tips. The medial axis has triple joints, so there is 1 form for k = 4 and 5, and 2, 2, 4, 6, 11, 18 and 37 forms for k = 6 to 12: 80 forms to test on.

The rule under test adds one limb at a time to any stretch of the figure so far. If every stretch is equally likely, a form T with k tips has the chance k! / (|Aut T| (2k-5)!!). Nothing is fitted. One number, alpha, tilts the choice: inner stretches weigh alpha, limbs weigh 1 - alpha. alpha = 1/2 is the counting law, 0 puts limbs only on limbs, 1 only on the body.

## What I know beforehand
- A first, coarser pass (256 pixels, another joint rule) saw all the figures. The sites in half 1 are therefore not new to me, only unread at this resolution and with this reading.
- Half 0 is explored in full. The halves are drawn by site (sha256 of "limbs-2026|source|site", modulo 2). They share sources, so a bias in an archive passes through both.
- Rough outlines pull figures towards the counting law: alpha is .71 in the smoothest fifth of half 0 and .62 in the roughest.
- The control sets (3 842 silhouettes of living things, random blobs, drawings 1 to 60 of each word in the sketch collection) have been read.

Frozen tables: figures 6644b9638b6eae4d, limbs c547d8f3904d5179, organisms eb111d3ba913f728 (first 16 characters of sha256).

## Predictions for half 1
Values from half 0 in brackets. All tests are code in `kode/confirm.py`.

1. **The count.** For k = 6 to 12 the counting law explains at least .85 of what can be explained [.92]; the correlation between observed and expected shares on log scales is at least .95 [.98]; at least 76 of the 80 forms are found [79].
2. **Everywhere.** On each of the six continents the law explains at least .70 [.81 to .98].
3. **Where.** alpha lies between .58 and .73 for all figures [.65], between .42 and .58 for humans [.51], and is at least .80 for vessels [.88]; humans < animals < vessels. alpha explains more than two other rules with one number: a sharpened count and a rule for how evenly joints split the figure [.99 against .95 and .97].
4. **Parts, not millimetres.** In the half of the figures with the longest limbs, equal chance per unit of length would give alpha near .40. alpha is at least .52 for all figures [.64] and for animals [.66], at least .75 for vessels [.90], and at least .455 for humans [.50].
5. **When.** At every k from 5 to 14 the chance of stopping lies between .17 and .30 [.20 to .26].
6. **What.** Limbs that follow each other round the outline are alike in length: at least .10 above the same limbs in any order [.14], and at most .03 for the next but one [-.03].
7. **Likeness without contact.** Among figures with equally many limbs, two from different continents share a form at least .90 times as often as two from one site [.97], and at least .75 times as often within one motif class [.85]. For human figures the rate is within .05 of the counting law at every distance [within .02].
8. **A drawing, not a body.** With the same numbers of limbs, alpha is at least .40 higher for carved animals than for silhouettes of mammals [.68 against .00], and the counting law explains at least .25 more [.89 against .50].
9. **The same number in new drawings.** Drawings 61 to 180 of each of the 47 animal words, not opened yet, give alpha between .50 and .80 [.66 in drawings 1 to 60], nearer to the carved animals than to the mammals.

## What makes a prediction fall
Any one of its thresholds is missed on half 1. Each prediction stands or falls alone, and all nine are reported.

## Bindings
- The code is not changed after this commit in a way that changes a test. A fault found later is reported with both results.
- Half 1 is opened once. Numbers for all figures together are reported as description, not as tests.
- Not sealed, and reported as exploration: the sketches read stroke by stroke, the recut figures at Aspeberget, the ledger in bits and the comparisons with random shapes.
- Agreement does not identify the process. Different ways of growing can give the same shares of forms (Aldous 2001).
