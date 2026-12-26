"""The first picture for shots.txt: where the goose's egg and the octopus's ink ball go, in plain shapes. KZMartMY draws them. Run from character/."""
from PIL import Image, ImageDraw
K = 2
im = Image.new("RGB", (1280 * K, 720 * K), (255, 0, 255)); d = ImageDraw.Draw(im)
def blob(box, fill, line=(40, 24, 20)):
    x0, y0, x1, y1 = [v * K for v in box]
    d.ellipse((x0, y0, x1, y1), fill=line); d.ellipse((x0 + 10 * K, y0 + 10 * K, x1 - 10 * K, y1 - 10 * K), fill=fill)
blob((200, 180, 480, 540), (250, 240, 214)); blob((255, 230, 330, 330), (255, 255, 250), (255, 255, 250))
blob((760, 200, 1080, 520), (74, 34, 120)); blob((830, 250, 900, 310), (190, 150, 240), (190, 150, 240))
im.resize((1280, 720), Image.LANCZOS).save("shot-gen/layout.png")
