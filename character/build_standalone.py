"""Build final/game-standalone.html: game.html with Phaser and every file it loads inlined, so it runs by
double-clicking (file://) with no web server. Run after any change to game.html or the assets in final/
(build_boss.py also calls it).

The files come from game.html's asset list (<script id="assets">): pictures become WebP data URLs, JSON files are
embedded parsed, all in window.HERO_SRC keyed by file name; game.html's loader reads them from there.

    python build_standalone.py [--unlock]    --unlock: a copy for testing, every level open on the map from the start
"""
import base64
import hashlib
import io
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from pack_atlas import pack

FIN = Path(__file__).resolve().parent / "final"
CACHE = FIN.parent / ".webp-cache"  # encoded WebP per picture, reused while the source is unchanged (not in git)
LOCK = "return !!LEVELS[n] && (builtLevels.filter(m => m < n).pop() || 0) <= this.best;"  # game.html progress.open
PHASER_TAG = '<script src="lib/phaser.min.js"></script>'
# the film at the start, from the 4K one (Intro/, 236 MB, not in git): ffmpeg -i NvetzUniverse_Intro.mp4 -vf scale=1920:-2:flags=lanczos
# -c:v libx264 -preset slower -crf 28 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart intro.mp4
FILM = "intro.mp4"
SFX_TAG = "<!-- sfx.js: the recorded sounds (Sfx.load fetches it; build_standalone.py puts it here) -->"  # audio-gen/pack_sfx.py
# picture -> WebP quality, alpha quality (pictures not named: 82, 85: side by side the same to the eye as 90 and a fifth
# smaller); None = lossless (the title logo is shown unaltered). The title's scenery fills the window: 90. The big looping sheets of SELECT CHARACTER: a quarter smaller, and
# still the same to the eye at 2.6 times their size. The two gate signs full of leaves: half the size, the same to the eye. The goose's sheet with its
# flight: a quarter smaller, the same to the eye
LOOPS = ("sel-mochi", "sel-cheer", "sel-capybara", "sel-bird")
QUALITY = {"logo.png": (None, 85), "title-fx.png": (95, 100), "menu-plate.jpg": (90, 85)} | {f"{n}.png": (75, 50) for n in LOOPS} | {f"goal-gate-{n}-anim.png": (70, 50) for n in ("kr", "km")} | {"goose.png": (76, 70)}
QUALITY |= {f"fx-{n}.png": (75, 60) for n in ("burst", "dust", "fire", "gust", "hand", "hurt", "item", "kick", "paw", "slash", "whirl")} | {"hero-moves.png": (75, 60), "seahorse.png": (75, 60), "hero-power.png": (None, 85)}  # the effects and Mochi's moves: a third smaller, the same to the eye; flat light on clear ground is smallest lossless
QUALITY |= {f"{n}.png": (75, 60) for n in ("spider", "spider-idle", "cricket", "scorpion", "down-6-anim", "goal-6-anim", "goal-gate-kv-anim", "level6-card-anim", "room-chime-anim")}  # level 6's big sheets: a third smaller, the same to the eye


def webp_bytes(name, src=None):
    """final/<name> (or src, a picture's bytes) as WebP bytes (build_web.py writes these as files, this build embeds them).

    Encoding at method=6 is slow, so each result is kept in .webp-cache/ under a hash of the source bytes and
    quality: an unchanged picture is reused, a changed one (or a new quality) is encoded again."""
    src = src or (FIN / name).read_bytes()
    q, aq = QUALITY.get(name, (82, 85))
    key = hashlib.sha256(src + f"|q={q}|a={aq}|sharp|m=6".encode()).hexdigest()[:24]
    cached = CACHE / f"{name}.{key}.webp"
    if cached.exists():
        return cached.read_bytes()
    img = Image.open(io.BytesIO(src))
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
    buf = io.BytesIO()
    if q is None:
        img.save(buf, "WEBP", lossless=True, method=6)
    else:
        img.save(buf, "WEBP", quality=q, alpha_quality=aq, method=6, use_sharp_yuv=True)
    CACHE.mkdir(exist_ok=True)
    for stale in CACHE.glob(f"{name}.*.webp"):  # one entry per picture (full name: kp-coin vs kp-coin-spin)
        stale.unlink()
    cached.write_bytes(buf.getvalue())
    return buf.getvalue()


def build_assets(html):
    """{file name: WebP bytes, or an atlas's JSON} for every file in game.html's asset list, atlases packed tight."""
    stills(html)
    files, packed = asset_files(html), {}
    atlases = [(f, files[i + 1]) for i, f in enumerate(files[:-1]) if files[i + 1].endswith(".json")]
    with ProcessPoolExecutor(6) as ex:
        for (png, js), (data, meta) in zip(atlases, ex.map(packed_png, atlases)):
            packed[png], packed[js] = data, meta
        jobs = [f for f in files if not f.endswith(".json")]
        done = dict(zip(jobs, ex.map(webp_bytes, jobs, [packed.get(f) for f in jobs])))
    return {f: packed[f] if f.endswith(".json") else done[f] for f in files}


def stills(html):
    """final/<sheet>-still.png for each "<sheet>Still" in the asset list: the sheet's first frame, which the title shows
    until the whole sheet is here (game.html playWhenHere)."""
    a = asset_list(html)
    for key, still in a["image"].items():
        if key.endswith("Still"):
            png, w, h = a["spritesheet"][key.removesuffix("Still")]
            Image.open(FIN / png).crop((0, 0, w, h)).save(FIN / still, optimize=True)


def packed_png(pair):
    im, meta = pack(*pair)
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=1)
    return buf.getvalue(), meta


def asset_list(html):
    m = re.search(r'<script type="application/json" id="assets">(.*?)</script>', html, re.S)
    assert m, "game.html has no asset list"
    return json.loads(m.group(1))


def asset_files(html):
    """Every file named in game.html's asset list."""
    a = asset_list(html)
    files = list(a["image"].values())
    for png, json_file in a["atlas"].values():
        files += [png, json_file]
    files += [v[0] for v in a["spritesheet"].values()]
    return files


def main():
    html = (FIN / "game.html").read_text(encoding="utf-8")
    if "--unlock" in sys.argv:
        assert html.count(LOCK) == 1, "game.html no longer locks its levels the expected way"
        html = html.replace(LOCK, "return !!LEVELS[n];")
    phaser = (FIN / "lib" / "phaser.min.js").read_text(encoding="utf-8")
    assert html.count(PHASER_TAG) == 1, "game.html no longer loads lib/phaser.min.js the expected way"
    assert "</script" not in phaser.lower(), "phaser.min.js would close the inline <script> early"
    assert html.count(SFX_TAG) == 1, "game.html no longer loads sfx.js the expected way"
    sfx = (FIN / "sfx.js").read_text(encoding="utf-8")
    src = {}
    for f, data in build_assets(html).items():
        src[f] = data if f.endswith(".json") else "data:image/webp;base64," + base64.b64encode(data).decode("ascii")
    # "</" escaped so no string in the JSON can end the <script> element
    data = json.dumps(src, separators=(",", ":")).replace("</", "<\\/")
    inline = f"<script>{phaser}</script>\n<script>window.HERO_SRC = {data};</script>"
    out = FIN / "game-standalone.html"
    assert html.count(f'"{FILM}"') == 1, f"game.html names {FILM} more or less than once"
    html = html.replace(f'"{FILM}"', f'"data:video/mp4;base64,{base64.b64encode((FIN / FILM).read_bytes()).decode("ascii")}"')
    html = html.replace(PHASER_TAG, inline).replace(SFX_TAG, f"<script>{sfx}</script>")
    for js in ("level1.js", "level2.js", "level3.js", "level4.js", "level5.js", "level6.js", "platformer.js"):  # the platform level's data and code
        tag, code = f'<script src="{js}"></script>', (FIN / js).read_text(encoding="utf-8")
        assert html.count(tag) == 1 and "</script" not in code.lower(), f"game.html no longer loads {js} the expected way"
        html = html.replace(tag, f"<script>{code}</script>")
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
