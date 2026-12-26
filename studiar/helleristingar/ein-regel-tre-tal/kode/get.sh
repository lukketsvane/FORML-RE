#!/bin/bash
# fetches the map files of the cities named in a list, one at a time, and does not read them
cd city; mkdir -p pbf
while read c; do [ -s pbf/$c.osm.pbf ] || { curl -sS -m 900 --retry 3 -A "shape-research/1.0" -o pbf/$c.part "https://download.bbbike.org/osm/bbbike/$c/$c.osm.pbf" && mv pbf/$c.part pbf/$c.osm.pbf; }; sleep .5; done < $(basename $1)
echo "done $1 $(ls pbf | wc -l) files $(du -sh pbf | cut -f1)"
