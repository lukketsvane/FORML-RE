# Sixth preregistration: what a building is for

Registered 2026-12-22T21:02:07Z, before any plan from the 42 cities below was looked at.

## What has been seen

All figures of the earlier registrations, and on them three statements that were found with the seals broken. A form is as common as the number of ways to draw it (the count). What sets kinds apart is what a new pair of limbs weighs, $w$, where 1 is the count. And given which joints a figure has, how they are strung together follows the count.

The third statement has not been tried on anything but figures drawn by hand, animals and chairs. Buildings are another matter, for they are designed, and their designers are known to like symmetry.

Buildings are taken from OpenStreetMap, in the city extracts of BBBike. Of 237 cities 53 were drawn by a hash of the name, Oslo was added, and these 54 were fetched. The program `kode/city.py` draws the outer outline of every building of at least 60 square metres and reads it as the figures on rock are read. Twelve cities had been read and looked at when this was written: Berlin, Karlsruhe, Konstanz, London, Muenchen, NewYork, Oranienburg, Rotterdam, Stuttgart, Utrecht, Wuerzburg, Wuppertal. They give 2 367 plans with six to twelve limbs, 931 of them clear. With close joints left open, a pair weighs .03 in terraces (95 per cent interval .00 to .03), .24 in flats (.16 to .33), 1.15 in schools (.78 to 1.62), 1.11 in hospitals (.61 to 1.74) and 1.93 in churches (1.32 to 2.93). Lines thrown at equal chance, as broad as these and with as many limbs, are read as 1.15, 1.23, 1.46, 1.68 and 1.74. For the last three uses taken together it is 1.27 against 1.62. In one and the same city a pair weighs 6.05 times as much in a school as in a block of flats (3.3 to 11.6). All of the distance between the plans and the count lies in the joints.

The other 42 cities were being read by the program when this was written. Of these at most the number of plans in each has been printed, and no plan, form or use has been seen: Alexandria, Balaton, Bangkok, Beijing, Bristol, Budapest, Calgary, Cambridge, ClermontFerrand, Dallas, Davis, DenHaag, Denver, Dublin, Duisburg, Emden, Genf, Heilbronn, Huntsville, Innsbruck, Kiel, Leipzig, Madison, Melbourne, Memphis, Miami, Muenster, Oslo, Osnabrueck, PhnomPenh, Porto, PortoAlegre, Saarbruecken, Saigon, Tehran, Tilburg, Turin, Vancouver, WarenMueritz, WashingtonDC, Waterloo, Zagreb. The remaining 183 cities have not been fetched.

## The question

Form follows function, wrote Sullivan. If what a building is for does anything to its form, it must move it away from what would have come anyway. How far, in which direction, and in which part of the form?

## Predictions

For plans from the 42 cities, with six to twelve limbs and the largest part more than .8 of the building, close joints left open. What a building is for is read from its tags, as `kode/function.py` has it.

| | Prediction |
|---|---|
| V | In one and the same city a pair weighs at least twice as much in a school as in a block of flats |
| W | In schools, hospitals and churches taken together a pair weighs between .6 and 1.6 times what it is read as in lines thrown at equal chance that are as broad and have as many limbs |
| X | In terraces a pair weighs at most .15, and in flats at most .5 |
| Y | Of the distance between all plans and the count at least 95 parts in 100 lie in the joints, and at least 90 for every use with 200 plans or more |
| Z | To be told what a building is for spares between 4 and 14 of 100 questions about its form, when the number of limbs, the count and one weight for all buildings are known, and the weights are learnt in other cities |

The code is `kode/houses.py`, run once on the 42 cities when all are read. Every prediction is reported, whatever the outcome.
