#!/bin/bash
# usage: all_tests.sh 0|1 ; runs every look's test on one half and keeps what it prints
for k in ${2:-ships rocks goats people size twins places rings}; do echo $k; done | xargs -P 3 -I{} sh -c '${PY:-python} -W ignore deep/{}/test.py '$1' > deep/log/{}-'$1'.txt 2> deep/log/{}-'$1'.err'
