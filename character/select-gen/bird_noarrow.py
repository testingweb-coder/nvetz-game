"""mon/selbird-master.png without its bow and its quiver of arrows: both stand clear of the body, so they are painted over
with the backdrop and the outline they covered is drawn again. Run from character/ after plan.sh's masters are made."""
import sys
from PIL import Image, ImageDraw, ImageFilter
Z = 4  # drawn at 4x, so the new edges are smooth
im = Image.open(sys.argv[1]).convert("RGB")
def at(pts, ox, oy, z): return [((ox + x / z) * Z, (oy + y / z) * Z) for x, y in pts]
quiver = at([(155, 528), (175, 490), (222, 435), (268, 368), (300, 335), (340, 300), (485, 122), (540, 128), (625, 82), (700, 172), (735, 200),
             (760, 165), (785, 140), (815, 185), (838, 235), (855, 280), (885, 312), (985, 378), (1142, 482), (1100, 530), (1090, 560), (1105, 620),
             (1052, 668), (1038, 700), (1035, 735), (1045, 765), (945, 835), (895, 885), (840, 930), (740, 995), (640, 1060), (560, 1095), (510, 1125),
             (350, 1190), (200, 900)], 730, 480, 5)
bow = at([(205, 928), (190, 940), (182, 962), (150, 1010), (120, 1060), (60, 1180), (15, 1280), (40, 1298), (640, 1298), (640, 0), (375, 0), (375, 330),
          (300, 560), (256, 652), (272, 680), (290, 735), (287, 760), (282, 830), (262, 880), (240, 905), (222, 922)], 1140, 340, 2)
mask = Image.new("L", (im.width * Z, im.height * Z), 0)
d = ImageDraw.Draw(mask)
for p in (quiver, bow): d.polygon(p, fill=255)
im.paste((255, 0, 255), (0, 0), mask.resize(im.size, Image.LANCZOS))
# where an arrow's tip lay over the ribbon, and the bow string over the far wing: their own colours back
touch = Image.new("RGB", mask.size); tm = Image.new("L", mask.size, 0)
for pts, o, c, w in (([(100, 425), (128, 418), (228, 418), (222, 432), (155, 512), (128, 512)], (730, 480, 5), (226, 74, 128), 0),
                     ([(245, 285), (262, 275), (330, 275), (322, 300), (272, 352), (255, 330)], (730, 480, 5), (196, 52, 106), 0),
                     ([(206, 878), (186, 928)], (1140, 340, 2), (66, 44, 36), 5)):
    p = at(pts, *o)
    for i, col in ((touch, c), (tm, 255)):
        d = ImageDraw.Draw(i)
        d.line(p, fill=col, width=w * Z) if w else d.polygon(p, fill=col)
im.paste(touch.resize(im.size, Image.LANCZOS), (0, 0), tm.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)))
line = Image.new("L", mask.size, 0)
d = ImageDraw.Draw(line)
for pts, o in (([(120, 545), (146, 515), (180, 475), (226, 422), (275, 358), (320, 308), (345, 285)], (730, 480, 5)),
               ([(752, 150), (790, 150), (822, 195), (846, 245), (868, 292), (900, 325)], (730, 480, 5)),
               ([(1050, 690), (1050, 735), (1052, 772), (955, 845), (905, 895), (850, 942), (750, 1007), (650, 1072), (570, 1107), (505, 1135)], (730, 480, 5)),
               ([(252, 640), (268, 688), (284, 735), (280, 800), (272, 850), (245, 895), (210, 922), (186, 935), (178, 958)], (1140, 340, 2))):
    p = at(pts, *o); d.line(p, fill=255, width=5 * Z, joint="curve")
    for x, y in (p[0], p[-1]): d.ellipse([x - 2.5 * Z, y - 2.5 * Z, x + 2.5 * Z, y + 2.5 * Z], fill=255)
im.paste((8, 4, 4), (0, 0), line.resize(im.size, Image.LANCZOS))
im.save(sys.argv[2])
