# the secret rooms, their props and the puzzle's pictures on KZMartMY, one job at a time (prompts.py); a job the server drops is
# refunded and tried again. The first clue is given Mochi's picture, the others the father's. Run from character/: sh secret-gen/gen.sh room1 [...]
for n in "$@"; do
  for try in 1 2 3; do
    [ -f secret-gen/$n.mp4 ] && break
    echo "== $n $(date +%H:%M:%S)"
    case $n in
      clue1) sh mon/l4/kz.sh secret-gen/$n.txt secret-gen/$n.mp4 i2v secret-gen/mochi.png;;
      clue*) sh mon/l4/kz.sh secret-gen/$n.txt secret-gen/$n.mp4 i2v secret-gen/father.png;;
      *) sh mon/l4/kz.sh secret-gen/$n.txt secret-gen/$n.mp4 t2v;;
    esac
  done
done
date +%H:%M:%S
