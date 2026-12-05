"""Build final/game-standalone.html: game.html with Phaser, the atlas PNG, its JSON and the background inlined,
so it runs by double-clicking (file://) with no web server. Run after build_final.py
(build_final.py also calls it).
"""
import base64
import json
from pathlib import Path

FIN = Path(__file__).resolve().parent / "final"
PHASER_TAG = '<script src="lib/phaser.min.js"></script>'


def main():
    html = (FIN / "game.html").read_text(encoding="utf-8")
    phaser = (FIN / "lib" / "phaser.min.js").read_text(encoding="utf-8")
    png = base64.b64encode((FIN / "hero-teal.png").read_bytes()).decode("ascii")
    atlas = json.loads((FIN / "hero-teal-phaser.json").read_text(encoding="utf-8"))
    assert html.count(PHASER_TAG) == 1, "game.html no longer loads lib/phaser.min.js the expected way"
    assert "</script" not in phaser.lower(), "phaser.min.js would close the inline <script> early"

    # "</" escaped so no string in the JSON can end the <script> element
    bg = base64.b64encode((FIN / "world.jpeg").read_bytes()).decode("ascii")
    boss_png = base64.b64encode((FIN / "boss.png").read_bytes()).decode("ascii")
    logo = "data:image/png;base64," + base64.b64encode((FIN / "logo.png").read_bytes()).decode("ascii")
    menu_bg = "data:image/jpeg;base64," + base64.b64encode((FIN / "menu-bg.jpg").read_bytes()).decode("ascii")
    btn_on = "data:image/png;base64," + base64.b64encode((FIN / "btn-on.png").read_bytes()).decode("ascii")
    btn_off = "data:image/png;base64," + base64.b64encode((FIN / "btn-off.png").read_bytes()).decode("ascii")
    select = {"selectPanel": "data:image/png;base64," + base64.b64encode((FIN / "select-panel.png").read_bytes()).decode("ascii")}
    for n in ("capybara", "cat", "bird"):  # carousel cut-outs, made by build_select.py
        select["sel" + n.capitalize()] = "data:image/png;base64," + base64.b64encode((FIN / f"select-{n}.png").read_bytes()).decode("ascii")
    select["pad"] = "data:image/png;base64," + base64.b64encode((FIN / "pad.png").read_bytes()).decode("ascii")  # phone buttons (build_pad.py)
    boss_json = json.loads((FIN / "boss-phaser.json").read_text(encoding="utf-8"))
    src = json.dumps({"png": "data:image/png;base64," + png, "json": atlas, "bg": "data:image/jpeg;base64," + bg,
                      "bossPng": "data:image/png;base64," + boss_png, "bossJson": boss_json, "logo": logo, "menuBg": menu_bg, "btnOn": btn_on, "btnOff": btn_off, **select},
                     separators=(",", ":")).replace("</", "<\\/")
    inline = f"<script>{phaser}</script>\n<script>window.HERO_SRC = {src};</script>"
    out = FIN / "game-standalone.html"
    out.write_text(html.replace(PHASER_TAG, inline), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
