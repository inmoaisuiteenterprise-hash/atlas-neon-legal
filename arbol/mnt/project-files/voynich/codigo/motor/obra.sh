# en el servidor de cálculo: trae las escenas y rinde los planos que se le pidan. bash obra.sh ID ID ...
set -e; U="https://github.com/$GITHUB_REPOSITORY.git"; mkdir -p /tmp/m/m3 /tmp/m/m3u /tmp/m/pz /tmp/m/usos /tmp/x; cd /tmp/x
B=$(git ls-remote $U | grep -oE "(salidas-voy-(esc1|exp1|exp2)-[a-z0-9]+|voynich-m3)$" | sort -u)
for b in $B; do ( for i in 1 2 3; do git clone -q --depth 1 -b $b $U $b && break || sleep 5; done ) & while [ $(jobs -r | wc -l) -ge 6 ]; do sleep .3; done; done; wait
for b in $B; do [ $b = voynich-m3 ] || cp $b/*.npy /tmp/m/m3/ 2>/dev/null || true; done; cp $PWD/voynich-m3/m3/* /tmp/m/m3/; cp $PWD/voynich-m3/m3u/* /tmp/m/m3u/; rm -rf /tmp/x/*; ls /tmp/m/m3 | wc -l
python3 -c "import ctypes;ctypes.CDLL('/tmp/m/mo/libreja.so')"
cd /mnt/project-files/voynich/codigo/motor; python3 ren.py -j 4 "$@"; ls /tmp/m/pz | wc -l
