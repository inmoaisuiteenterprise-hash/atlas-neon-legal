#!/bin/bash
# cola.sh: rinde las escenas fijas de Cycles de dos en dos. uso: bash cola.sh "VAR=x" "VAR=y IZ=.. NOM=.." ...
cd "$(dirname "$0")"; export SPP=${SPP:-36}
uno(){ env $1 nice -n 5 python3 escenas.py > "/tmp/w/r_${1//[ =.]/_}.log" 2>&1; echo "hecho $1 $(date +%T)" >> /tmp/w/cola.log; }
for a in "$@"; do uno "$a" & while [ $(jobs -rp | wc -l) -ge ${J:-2} ]; do wait -n; done; done; wait
