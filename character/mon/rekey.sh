# rekey.sh <dir>...: key each clip's uncropped 16:9 Nexabot video (raw169.mp4) instead of the clip cropped back to the
# square still (takes/t01/media/clip.mp4), so a tail or a recoil reaching past the still's square is kept
V=~/tools/agent-sprite-forge/skills/video2dsprite/scripts/video2dsprite.py
for d in "$@"; do
  [ -d $d/keyed-crop ] || mv $d/keyed $d/keyed-crop
  python $V process --video $d/raw169.mp4 --output-dir $d/keyed --matte soft --reference $d/in169.png --fps 0 > $d/rekey.log 2>&1 && echo "ok $d $(ls $d/keyed/frames-clean | wc -l)" || echo "FAIL $d"
done
