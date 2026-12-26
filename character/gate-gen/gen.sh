# the gates (doors opening) and the portal (its swirl turning) on KZMartMY, one job at a time, from layout.py's pictures; a job
# the server drops is refunded and tried again. Run from character/: sh gate-gen/gen.sh gate1 [...]
for n in "$@"; do
  for try in 1 2 3; do
    [ -f gate-gen/$n.mp4 ] && break
    echo "== $n $(date +%H:%M:%S)"; sh mon/l4/kz.sh gate-gen/$n.txt gate-gen/$n.mp4 sfv gate-gen/$n.png
  done
done
date +%H:%M:%S
