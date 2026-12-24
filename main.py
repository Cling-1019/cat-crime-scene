import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(nodes[i], nodes[i + 1] + 1):
                set_px(x, y, color)


def thick_line(x0, y0, x1, y1, r, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        circle(int(x0 + (x1 - x0) * i / steps), int(y0 + (y1 - y0) * i / steps), r, color)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


WALL = (232, 238, 240)
FLOOR = (176, 140, 104)
ORANGE = (232, 150, 70)
DARK = (60, 44, 30)
WHITE = (255, 252, 246)
PINK = (242, 176, 168)
SOIL = (96, 64, 40)
LEAF = (72, 150, 84)
POT = (196, 96, 64)


def draw():
    rect(0, 0, W, H, WALL)
    rect(0, 740, W, H, FLOOR)
    for x in range(0, W, 128):
        rect(x, 740, x + 5, H, (150, 116, 84))
    # picture frame, slightly crooked
    polygon([(110, 110), (390, 140), (375, 380), (95, 350)], (120, 88, 56))
    polygon([(135, 140), (365, 165), (353, 350), (122, 325)], (206, 226, 232))
    circle(250, 235, 52, (255, 214, 140))
    polygon([(140, 330), (240, 250), (350, 345)], LEAF)
    # proud orange cat, chest out
    thick_line(300, 830, 180, 760, 36, ORANGE)
    thick_line(180, 760, 205, 640, 32, ORANGE)
    ellipse(470, 700, 205, 185, ORANGE)
    ellipse(470, 740, 125, 125, WHITE)
    polygon([(330, 350), (375, 165), (475, 305)], ORANGE)
    polygon([(610, 350), (565, 165), (465, 305)], ORANGE)
    polygon([(360, 310), (382, 215), (442, 290)], PINK)
    polygon([(580, 310), (558, 215), (498, 290)], PINK)
    ellipse(470, 425, 195, 175, ORANGE)
    for x in (400, 470, 540):
        thick_line(x, 268, x, 325, 9, (196, 110, 44))
    # closed smug eyes, chin up
    thick_line(365, 425, 425, 425, 8, DARK)
    thick_line(515, 425, 575, 425, 8, DARK)
    polygon([(455, 480), (485, 480), (470, 500)], PINK)
    thick_line(470, 500, 470, 516, 4, DARK)
    thick_line(470, 516, 440, 528, 4, DARK)
    thick_line(470, 516, 500, 528, 4, DARK)
    ellipse(370, 505, 40, 24, PINK)
    ellipse(570, 505, 40, 24, PINK)
    ellipse(420, 865, 58, 30, WHITE)
    ellipse(525, 865, 58, 30, WHITE)
    # overturned flowerpot, soil trail, fallen plant
    ellipse(800, 870, 185, 48, SOIL)
    ellipse(700, 900, 110, 32, SOIL)
    polygon([(760, 690), (905, 735), (870, 855), (725, 810)], POT)
    ellipse(762, 750, 36, 66, (214, 122, 84))
    ellipse(762, 750, 22, 48, SOIL)
    thick_line(730, 800, 620, 860, 10, LEAF)
    for x, y, rx, ry in [(640, 835, 52, 24), (600, 880, 58, 26), (680, 895, 46, 22), (575, 825, 40, 20)]:
        ellipse(x, y, rx, ry, LEAF)
    circle(618, 858, 22, (240, 120, 140))
    circle(618, 858, 8, (255, 214, 120))
    for x, y, r in [(905, 905, 15), (945, 865, 11), (660, 940, 12), (870, 945, 9)]:
        circle(x, y, r, SOIL)
    # soil paw prints leading away
    for cx, cy in [(640, 925), (560, 955), (480, 930)]:
        ellipse(cx, cy, 17, 13, SOIL)
        for dx in (-20, -7, 7, 20):
            circle(cx + dx, cy - 20, 6, SOIL)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
