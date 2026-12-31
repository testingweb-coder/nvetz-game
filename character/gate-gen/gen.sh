# the gates (doors opening) and the portal (its swirl turning) on KZMartMY, one job at a time, from layout.py's pictures (gate6: from words alone); a job
# the server drops is refunded and tried again. Run from character/: sh gate-gen/gen.sh gate1 [...]
for n in "$@"; do
  for try in 1 2 3; do
    [ -f gate-gen/$n.mp4 ] && break
    echo "== $n $(date +%H:%M:%S)"; if [ -f gate-gen/$n.png ]; then sh mon/l4/kz.sh gate-gen/$n.txt gate-gen/$n.mp4 sfv gate-gen/$n.png; else sh mon/l4/kz.sh gate-gen/$n.txt gate-gen/$n.mp4 t2v; fi
  done
done
date +%H:%M:%S
