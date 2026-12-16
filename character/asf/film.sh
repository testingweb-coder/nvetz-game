# film.sh <action dir> [prompt file]: Nexabot clip from the ASF job input, padded to 16:9, cropped back, saved as takes/t01/media/clip.mp4
# the 16:9 padding takes the input's own key colour (its corner pixel): magenta, or green for purple-pink characters
d=$1; tk=${3:-t01}; p=${2:-$d/takes/$tk/prompt.txt}; t=$d/takes/$tk/media; mkdir -p $t  # film.sh <dir> [prompt] [take]
read W H < <(python -c "from PIL import Image;im=Image.open('$d/job/input.png');print(*im.size)" | tr -d "\r")
CW=$(( (H*16/9 + 1) / 2 * 2 )); [ $CW -lt $W ] && CW=$W
python -c "
from PIL import Image; im=Image.open('$d/job/input.png').convert('RGB'); c=Image.new('RGB',($CW,$H),im.getpixel((0,0))); c.paste(im,(($CW-$W)//2,0)); c.save('$d/in169.png')"
python ../gen_nexabot.py "$(cat $p)" $d/raw169.mp4 --start-frame $d/in169.png --resolution 1080 --duration 5 || exit 1
read cw x0 < <(python -c "s=1080/$H; print(round($W*s), round(($CW-$W)/2*s))" | tr -d "\r")
ffmpeg -v error -y -i $d/raw169.mp4 -vf "crop=$cw:1080:$x0:0,scale=$W:$H:flags=lanczos" -c:v libx264 -crf 14 -pix_fmt yuv420p $t/clip.mp4 && echo "ok $d"
