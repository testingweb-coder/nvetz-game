# plan.sh [name...]: the select screen's three characters: masters on magenta from their finished pictures, then ASF's 16:9 set with our
# prompts (mon/l4/prompts.py). From character/. Then: SEC=5 bash mon/l4/film.sh selmochi idle cast, ... selcapy idle, selbird idle
set -e
F=~/tools/agent-sprite-forge/skills
export -n ARK_API_KEY; unset ARK_API_KEY
python - "$@" <<'PY'
import sys; sys.path.insert(0, ".")
import numpy as np
from PIL import Image
import build_select as b
for n, f, white in (("selmochi", b.ROOT / "mochi2" / "base.png", 1), ("selcapy", b.GEN / "nb21-capybara.png", 0), ("selbird", b.GEN / "nb21-bird.png", 0)):
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    a = Image.fromarray(b.key_white(f) if white else b.key_magenta_trim(f), "RGBA")
    a = a.crop(a.split()[3].point(lambda v: 255 * (v > 128)).getbbox())
    a.thumbnail((900, 820 if n == "selmochi" else 900), Image.LANCZOS)  # room over Mochi for the jump
    c = Image.new("RGBA", (2048, 1152), (255, 0, 255, 255))
    c.alpha_composite(a, ((2048 - a.width) // 2, 1060 - a.height))
    c.convert("RGB").save(f"mon/{n}-master.png"); print(n, a.size)
PY
for n in ${@:-selmochi selcapy selbird}; do
  [ $n = selbird ] && python select-gen/bird_noarrow.py mon/selbird-master.png mon/selbird-master.png  # no bow, no arrows
  rm -rf mon/asf/$n-m mon/asf/$n-w
  python mon/l4/prompts.py --spec $n
  [ $n = selmochi ] && z="--subject-height 700 --top-margin 270" || z="--subject-height 860 --top-margin 110"  # big: shown up to ~600 px tall
  python $F/generate2dsprite/scripts/master_still.py approve $z --still mon/$n-master.png --spec mon/l4/$n.json --output-dir mon/asf/$n-m 2>&1 | grep -o '"status": "[a-z]*"'
  acts=$(python mon/l4/prompts.py --actions $n | tr -d '\r')
  (cd mon/asf && python plan_wide.py --master $n-m/master.json --output-dir $n-w --actions $acts --target-height 512 --max-takes 1 --formats png > $n-plan.log 2>&1 \
    && python $F/video2dsprite/scripts/sprite_set.py run --plan $n-w/set_plan.json > $n-w/run0.log 2>&1 || true)
  python mon/l4/prompts.py $n
done
