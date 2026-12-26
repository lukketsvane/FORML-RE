# Tenth preregistration: a line or a body

Registered 2026-12-26T03:11:05Z, before any figure with a joint in doubt had been sorted by the breadth of its body.

## The question

Of all clear figures from rock it is as if four in ten were held to a row and the rest came by the count. Among the ships and the goats we think we know what held them. Among the others, nearly two thirds of the held, we did not, and the paper calls that its largest hole.

There may be a simple answer, and it does not ask what a figure shows. Some figures are drawn as a line with strokes hung on it, and the line is hardly broader than the strokes. Others have a body, many times broader than the limbs. Whatever is hung on one line sits in a row. So the line that was laid down first may be what held them, and where there is a body instead the limbs may come by the count.

## The measure

The breadth of the broadest stretch between two joints, divided by the breadth of an ordinary limb (the median limb of the figure). Each is measured over the middle of its length, away from the joints. It is the same however the limbs are strung, and forks do not enter it. The program is `kode/kort/g12/line_body.py`.

## What has been seen

The 7,944 clear figures with six to twelve limbs, sorted by this measure when everything was open. The share held to a row is what is left over when the rest come by the count. Limits hold 95 times in 100 and come from picking places anew by lot.

| the body is | figures | held, of 100 | a fork weighs |
|---|---|---|---|
| up to 1.3 times as broad as the limbs | 1,193 | 76 (71 to 81) | .17 |
| 1.3 to 2 times | 2,336 | 62 (57 to 67) | .28 |
| 2 to 3 times | 1,838 | 33 (27 to 38) | .55 |
| 3 to 4.5 times | 1,332 | 22 (17 to 28) | .68 |
| 4.5 to 6 times | 611 | 16 (9 to 24) | .76 |
| over 6 times | 634 | 0 (0 to 2) | 1.15 |

Within one kind of figure, one book and one number of limbs the slimmer half is held by 57 of 100 and the broader half by 33. The slimmest third is held more than the broadest in ships (93 and 64), goats (73 and 11), other four-legged animals (61 and 7) and people (31 and 1), in paintings (26 and 2) and carvings (73 and 15), and in Africa, Asia, Europe, North America and Oceania.

The program does not make this by itself. We took the 2,357 clear figures whose body is at most 1.6 times as broad as the limbs, kept the limbs, made the bodies broader and broader and let the program read them again. The clear ones are held by 76 of 100 as they are, by 77 with bodies 4.5 times as broad and by 70 with bodies eight times as broad. Those whose joints came in doubt on the way go from 62 with bodies twice as broad to 53 with bodies eight times as broad.

## What has not been seen

The 19,747 figures with six to twelve limbs and a joint in doubt. They are two and a half times as many, from 3,312 places in 40 countries. Their breadth has been measured in the same run as that of the clear ones, and it has not been looked at, neither by itself nor with their forms. Their forms have been seen before, all together and by kind.

## How it is read

`python g12/line_open.py doubt`, run once. The figures are read as in the paper when doubtful joints are let in. Thirds are cut among figures with as many limbs. Limits come from places picked anew.

## Predictions

| | Prediction, for figures with a joint in doubt | In the clear figures |
|---|---|---|
| 1 | Figures whose body is at most twice as broad as the limbs are held more than those whose body is over 4.5 times as broad, by at least 30 of 100 | 66 and 6 |
| 2 | Of those whose body is over six times as broad at most 10 of 100 are held, and a fork weighs between .80 and 1.25 | 0, and 1.15 |
| 3 | Within one kind, one book and one number of limbs the slimmer half is held more than the broader half, by at least 10 of 100 | 57 and 33 |
| 4 | In ships, in goats and in other four-legged animals, each by itself, the slimmest third is held more than the broadest | 93 and 64, 73 and 11, 61 and 7 |
| 5 | So it is in people | 31 and 1 |
| 6 | So it is in Africa, Asia, Europe, North America and Oceania, each by itself | five of five |

By our own reckoning numbers 1 and 5 are the likeliest to fall, for doubtful joints pull a crowd towards the count, and the people lie near it already.

## An open question

In outlines of living things nobody hung the limbs on a line. 1,414 such outlines have six to twelve limbs. Their breadth has not been measured. If the slope is there too, it belongs to slender things as such. If it is not, it belongs to the hand. We make no prediction. `python g12/line_living.py`, run once.

Every outcome is reported, whatever it is.
