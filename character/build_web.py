"""Build docs/ (the GitHub Pages site): game.html as index.html plus its assets as separate files, the pictures as
WebP. Much smaller than the 14 MB standalone page, loads its files in parallel and the browser caches them between
visits. Run after any change to game.html or the assets in final/.

The asset URLs in index.html get this build's stamp instead of game.html's per-load Date.now(), so a returning visitor
reuses the cached files until the next build. game.html itself is unchanged: it still loads the PNG/JPEG files for
local work. Needs Pillow with WebP support.
"""
import json
import shutil
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
DOCS = ROOT.parent / "docs"
ICON = ROOT.parent / "logo" / "Nvetz Universe Fantasy RPG Icon.png"  # home-screen icon: square, its own rounded gold frame
ICON_RADIUS = 0.272  # that frame's corner radius / width (measured: the frame starts 100 px in along the 1254 px diagonal)
# picture -> WebP quality; None = lossless (the title logo is shown unaltered)
PICTURES = {
    "hero-teal.png": 90, "boss.png": 90, "world.jpeg": 85, "menu-bg.jpg": 85, "logo.png": None,
    "btn-on.png": 90, "btn-off.png": 90, "select-panel.png": 90, "pad.png": 90,
    "select-capybara.png": 90, "select-cat.png": 90, "select-bird.png": 90,
}
COPY = ["hero-teal-phaser.json", "boss-phaser.json", "lib/phaser.min.js"]
STAMP_FROM = "const v = Date.now(); // cache-buster: always load the latest atlas"


def main():
    html = (FIN / "game.html").read_text(encoding="utf-8")
    assert html.count(STAMP_FROM) == 1, "game.html no longer sets its cache-buster the expected way"
    stamp = str(int(time.time()))
    html = html.replace(STAMP_FROM, f'const v = "{stamp}"; // build stamp (build_web.py): cached until the next build')
    (DOCS / "lib").mkdir(parents=True, exist_ok=True)
    total = 0
    for name, q in PICTURES.items():
        src = FIN / name
        out = DOCS / (src.stem + ".webp")
        img = Image.open(src)
        img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
        if q is None:
            img.save(out, "WEBP", lossless=True, method=6)
        else:
            img.save(out, "WEBP", quality=q, method=6)
        if name.startswith("select-") and name != "select-panel.png":
            continue  # named in a template string in game.html: renamed below, once, for all three
        assert html.count(name + "?v=") >= 1, f"game.html does not load {name}"
        html = html.replace(name + "?v=", out.name + "?v=")
        total += out.stat().st_size
        print(f"{name:22} {src.stat().st_size / 1e6:6.2f} MB -> {out.name:22} {out.stat().st_size / 1e6:6.2f} MB")
    # the three carousel figures: loaded as `select-${n}.png?v=`
    tpl = "`select-${n}.png?v=`"
    assert html.count(tpl) == 1, "game.html no longer loads the carousel figures the expected way"
    html = html.replace(tpl, "`select-${n}.webp?v=`")
    for n in ("capybara", "cat", "bird"):
        p = DOCS / f"select-{n}.webp"
        total += p.stat().st_size
        print(f"select-{n}.png -> {p.name} {p.stat().st_size / 1e6:.2f} MB")
    for name in COPY:
        shutil.copyfile(FIN / name, DOCS / name)
        total += (DOCS / name).stat().st_size
    assert ".png?v=" not in html.replace("hero-teal-phaser.json", "") and ".jpeg?v=" not in html and ".jpg?v=" not in html, \
        "game.html loads a picture build_web.py does not convert: add it to PICTURES"
    # the home-screen icon too: iPhone keeps an icon by its URL, so a new icon needs a new URL
    for link in ('href="manifest.webmanifest"', 'href="icon-180.png"'):
        assert html.count(link) == 1, f"game.html no longer has {link}"
        html = html.replace(link, link[:-1] + f'?v={stamp}"')
    # home-screen app: Add to Home Screen opens it fullscreen and sideways. The icon file is used as it is, shrunk and
    # sharpened (a big shrink leaves it soft); the black outside its rounded frame becomes transparent, which iPhone
    # never shows (its own corner mask cuts deeper) and Android would otherwise show as black corners
    art = Image.open(ICON).convert("RGB")
    for size in (180, 192, 512):
        icon = art.resize((size, size), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 2)).convert("RGBA")
        k = 4  # mask drawn 4x and shrunk: smooth edge
        mask = Image.new("L", (size * k, size * k), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * k - 1, size * k - 1), radius=round(size * k * ICON_RADIUS), fill=255)
        icon.putalpha(mask.resize((size, size), Image.LANCZOS))
        icon.save(DOCS / f"icon-{size}.png", optimize=True)
    manifest = {
        "name": "Nvetz Universe", "short_name": "Nvetz", "start_url": ".", "display": "fullscreen",
        "orientation": "landscape", "background_color": "#0d1a22", "theme_color": "#0d1a22",
        "icons": [{"src": f"icon-{n}.png?v={stamp}", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)],
    }
    (DOCS / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    total += (DOCS / "index.html").stat().st_size
    print(f"docs/: {total / 1e6:.1f} MB in all")


if __name__ == "__main__":
    main()
