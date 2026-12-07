"""Build final/game-standalone.html: game.html with Phaser and every file it loads inlined, so it runs by
double-clicking (file://) with no web server. Run after any change to game.html or the assets in final/
(build_final.py and build_boss.py also call it).

The files come from game.html's asset list (<script id="assets">): pictures become WebP data URLs, JSON files are
embedded parsed, all in window.HERO_SRC keyed by file name; game.html's loader reads them from there.
"""
import base64
import io
import json
import re
from pathlib import Path

from PIL import Image

FIN = Path(__file__).resolve().parent / "final"
PHASER_TAG = '<script src="lib/phaser.min.js"></script>'
SFX_TAG = '<script src="sfx.js"></script>'  # the recorded sound clips (audio-gen/pack_sfx.py)
# picture -> WebP quality (pictures not named: 90); None = lossless (the title logo is shown unaltered)
QUALITY = {"world-1.jpeg": 85, "menu-bg.jpg": 85, "logo.png": None}


def webp_bytes(name):
    """final/<name> as WebP bytes (build_web.py writes these as files, this build embeds them)."""
    img = Image.open(FIN / name)
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
    q = QUALITY.get(name, 90)
    buf = io.BytesIO()
    if q is None:
        img.save(buf, "WEBP", lossless=True, method=6)
    else:
        img.save(buf, "WEBP", quality=q, method=6)
    return buf.getvalue()


def asset_files(html):
    """Every file named in game.html's asset list (build_web.py uses this too)."""
    m = re.search(r'<script type="application/json" id="assets">(.*?)</script>', html, re.S)
    assert m, "game.html has no asset list"
    a = json.loads(m.group(1))
    files = list(a["image"].values())
    for png, json_file in a["atlas"].values():
        files += [png, json_file]
    files += [png for png, _ in a["spritesheet"].values()]
    return files


def main():
    html = (FIN / "game.html").read_text(encoding="utf-8")
    phaser = (FIN / "lib" / "phaser.min.js").read_text(encoding="utf-8")
    assert html.count(PHASER_TAG) == 1, "game.html no longer loads lib/phaser.min.js the expected way"
    assert "</script" not in phaser.lower(), "phaser.min.js would close the inline <script> early"
    assert html.count(SFX_TAG) == 1, "game.html no longer loads sfx.js the expected way"
    sfx = (FIN / "sfx.js").read_text(encoding="utf-8")
    src = {}
    for f in asset_files(html):
        p = FIN / f
        if p.suffix == ".json":
            src[f] = json.loads(p.read_text(encoding="utf-8"))
        else:
            src[f] = "data:image/webp;base64," + base64.b64encode(webp_bytes(f)).decode("ascii")
    # "</" escaped so no string in the JSON can end the <script> element
    data = json.dumps(src, separators=(",", ":")).replace("</", "<\\/")
    inline = f"<script>{phaser}</script>\n<script>window.HERO_SRC = {data};</script>"
    out = FIN / "game-standalone.html"
    html = html.replace(PHASER_TAG, inline).replace(SFX_TAG, f"<script>{sfx}</script>")
    for js in ("level1.js", "platformer.js"):  # the platform level's data and code
        tag, code = f'<script src="{js}"></script>', (FIN / js).read_text(encoding="utf-8")
        assert html.count(tag) == 1 and "</script" not in code.lower(), f"game.html no longer loads {js} the expected way"
        html = html.replace(tag, f"<script>{code}</script>")
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
