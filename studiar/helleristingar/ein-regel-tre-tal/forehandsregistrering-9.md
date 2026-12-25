# Ninth preregistration: when the chair came down to the line

Registered 2026-12-25T23:31:37Z, before the program had read the form of any chair named under *The chairs*.

## The question

Form follows function as far as function goes, the paper says, and after that it follows the number of ways to make it. If that is so it should show in made things as well, and in a place where design history has long looked for something else. The chairs made before the modern movement carry much that custom asks for and sitting does not, two cornered posts at the top of the back above all. The modern movement struck such things out in the name of function. What was left when they were gone? If it was function, the forms of modern chairs should still lie away from the count. If it was nothing in particular, they should lie on it.

## What has been seen

The first set of chairs is the author's own, 1,905 from Nasjonalmuseet and the Victoria and Albert Museum, read in the fourth round. They were laid out by year today, when everything was open. This is what was found, with doubtful joints let in, in chairs with six to twelve limbs that have a year.

| | chairs | rows | by the count | a fork weighs | with six limbs, rows |
|---|---|---|---|---|---|
| before 1925 | 82 | 46 | 63.9 | 2.55 (1.68 to 3.94) | 37 of 64 |
| since 1925 | 57 | 43 | 44.4 | 1.32 (.65 to 2.34) | 36 of 41 |

Of the clear ones with six limbs none of the 12 made before 1929 is a row, and 11 of the 12 made since are.

Part of it is the photographer. Old chairs are oftener taken square on, and then two legs on each side come from one joint. Square on, 11 of 28 old chairs are rows where the count gives 21.6. From the side it is 35 of 54 for 42.3. Of the new ones it is 6 of 8 for 6.2, and 37 of 49 for 38.2.

The dividing year was chosen after looking, as the year in which Breuer bent the first tube.

## The chairs

All chairs that can be had from six other museums: the Art Institute of Chicago, the Minneapolis Institute of Art, the Cleveland Museum of Art, the Museum of Modern Art, the Metropolitan Museum of Art and the Rijksmuseum. `choose.py` takes them by their titles, one chair to a photograph, with a year that lies wholly on one side of 1925. That is 1,893 chairs, 1,487 before and 406 since.

Each is cut out of its photograph by a network that knows nothing of this question (ISNet, general use). Whatever is not joined to the edge of the photograph is chair, as in the first set. The way of cutting was tried on 120 photographs from the V&A whose chairs had been read before. Where the net is in doubt about no more than 20 of 100 parts of the chair, it gives as many limbs as the first reading in 81 cases of 100, and as many to within one in 97.

Left out by rule: chairs in several pieces (less than 80 of 100 parts in the largest), those that touch the edge of the photograph (more than 2 of 100 parts of the edge), and those where the net is in doubt about more than 20 of 100 parts. Chairs whose shapes cover each other by 93 of 100 count as one.

Titles, years and photographs have been fetched, and the cutting has begun. No form has been read. Some 120 of the cut-outs have been counted, and none has been looked at.

## How it is read

`python chairs9/read9.py open`, run once, with the program that read the first chairs and all the rocks. Six to twelve limbs, doubtful joints let in. Limits come from picking the chairs anew by lot.

## Predictions

| | Prediction | First set |
|---|---|---|
| 1 | Before 1925 a fork weighs more than one, and so does the lower limit | 2.55, from 1.68 |
| 2 | Since 1925 it weighs between .6 and 1.8 | 1.32 |
| 3 | Before 1925 it weighs at least 1.25 times as much as since | 1.9 times |
| 4 | With six limbs the share of rows is at least 10 of 100 greater since 1925 than before | 88 and 58 of 100 |
| 5 | Among chairs photographed from the side alone, the rows fall further short of the count before 1925 than since | 14 and 2 of 100 |

By our own reckoning numbers 3 and 5 are the likeliest to fall.

Every prediction is reported, whatever the outcome.
