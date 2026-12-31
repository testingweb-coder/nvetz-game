"""Build docs/ (the GitHub Pages site): game.html as index.html plus its assets as separate files, the pictures as
WebP. Much smaller than the 14 MB standalone page, loads its files in parallel and the browser caches them between
visits. Run after any change to game.html or the assets in final/.

The files come from game.html's asset list. Each URL in index.html carries its file's own ?v= (a hash of what is in it),
so after a build a returning visitor downloads only the files that changed. game.html itself is unchanged: it still
loads the PNG/JPEG files for local work. Needs Pillow with WebP support.
"""
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from build_standalone import FILM, build_assets

ROOT = Path(__file__).resolve().parent
FIN = ROOT / "final"
DOCS = ROOT.parent / "docs"
ICON = ROOT.parent / "logo" / "Nvetz Universe Fantasy RPG Icon.png"  # home-screen icon: square, its own rounded gold frame
ICON_RADIUS = 0.272  # that frame's corner radius / width (measured: the frame starts 100 px in along the 1254 px diagonal)


def versioned(name):
    return f"{name}?v={hashlib.sha256((DOCS / name).read_bytes()).hexdigest()[:10]}"


def main():
    html = (FIN / "game.html").read_text(encoding="utf-8")
    (DOCS / "lib").mkdir(parents=True, exist_ok=True)
    total = 0
    # every file in game.html's asset list: pictures become WebP (renamed in the list), JSON files are written small
    kept = {f"icon-{n}.png" for n in (180, 192, 512)} | {"index.html", "manifest.webmanifest", "_routes.json"}
    for name, data in build_assets(html).items():
        out = DOCS / (name if name.endswith(".json") else Path(name).stem + ".webp")
        out.write_bytes(json.dumps(data, separators=(",", ":")).encode() if name.endswith(".json") else data)
        assert html.count(f'"{name}"') == 1, f"game.html names {name} more than once"
        html = html.replace(f'"{name}"', f'"{versioned(out.name)}"')
        kept.add(out.name)
        total += out.stat().st_size
    for name in (FILM, "sw.js", "_worker.js", "lib/phaser.min.js", "sfx.js", "level1.js", "level2.js", "level3.js", "level4.js", "level5.js", "level6.js", "platformer.js"):
        shutil.copyfile(FIN / name, DOCS / name)
        kept.add(name)
        total += (DOCS / name).stat().st_size
    for f in DOCS.iterdir():  # a picture the game no longer names (.nojekyll and the like stay)
        if f.suffix in (".webp", ".json") and f.name not in kept:
            print("removed", f.name)
            f.unlink()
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
        "icons": [{"src": versioned(f"icon-{n}.png"), "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)],
    }
    (DOCS / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    # the home-screen icon too: iPhone keeps an icon by its URL, so a new icon needs a new URL
    # and the game's scripts: a phone kept the old platformer.js after a push
    for name in (FILM, "manifest.webmanifest", "icon-180.png", "lib/phaser.min.js", "sfx.js", "level1.js", "level2.js", "level3.js", "level4.js", "level5.js", "level6.js", "platformer.js"):
        assert html.count(f'"{name}"') == 1, f"game.html names {name} more or less than once"
        html = html.replace(f'"{name}"', f'"{versioned(name)}"')
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    # only the film passes through _worker.js on Cloudflare Pages
    (DOCS / "_routes.json").write_text(json.dumps({"version": 1, "include": [f"/{FILM}"], "exclude": []}), encoding="utf-8")
    # without it Cloudflare Pages answers a file that is not there with the game's page and "200", and sw.js would keep that
    (DOCS / "404.html").write_text("<!DOCTYPE html>\n<title>nvetz</title>\n<p>Page not found.</p>\n", encoding="utf-8")
    total += (DOCS / "index.html").stat().st_size
    print(f"docs/: {total / 1e6:.1f} MB in all")


if __name__ == "__main__":
    main()
