#!/usr/bin/env python3
"""Draw entry.png: a tiny flour-dusted kitchen robot proudly hoisting a
hilariously lopsided sourdough loaf. Programmatic PIL illustration,
rendered at 3x and downscaled to 1024x1024 for smooth edges."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersampling factor
W = 1024 * S
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# palette
INK = (91, 58, 42)         # warm brown outline
CREAM = (255, 244, 224)
CREAM_SH = (238, 214, 182)
TEAL = (43, 156, 150)
TEAL_D = (27, 110, 108)
CORAL = (244, 108, 88)
CORAL_D = (214, 78, 62)
FACE = (38, 58, 74)        # dark face plate
GLOW = (255, 240, 200)
PINK = (255, 150, 150)
CRUST = (214, 138, 62)
CRUST_L = (240, 183, 102)
CRUST_D = (166, 94, 38)
FLOUR = (255, 252, 245)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def smooth_closed(pts, samples=14):
    """Catmull-Rom spline through pts, closed loop -> dense polygon."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x * S, y * S))
    return out


def smooth_open(pts, samples=16):
    pts = [pts[0]] + list(pts) + [pts[-1]]
    n = len(pts)
    out = []
    for i in range(1, n - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x * S, y * S))
    out.append((pts[-2][0] * S, pts[-2][1] * S))
    return out


_GRAD_CACHE = {}


def vgrad(top, bottom):
    """Vertical gradient image the size of the canvas (cached)."""
    key = (top, bottom)
    if key not in _GRAD_CACHE:
        g = Image.new("RGB", (1, 1024))
        for y in range(1024):
            t = y / 1023
            g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t)
                                     for i in range(3)))
        _GRAD_CACHE[key] = g.resize((W, W))
    return _GRAD_CACHE[key].copy()


def shape(img, pts, top, bottom, outline=INK, ow=6):
    """Fill a smooth closed shape with a vertical gradient + outline."""
    poly = smooth_closed(pts)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    grad = vgrad(top, bottom)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.line(poly + [poly[0]], fill=outline, width=ow * S, joint="curve")
    return mask


def shade(img, mask, cx, cy, rx, ry, color, alpha, blur=26):
    """Soft translucent ellipse clipped to mask (light / shadow modelling)."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                  fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S // 3))
    a = layer.split()[3]
    from PIL import ImageChops
    layer.putalpha(ImageChops.multiply(a, mask))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def ellipse(img, cx, cy, rx, ry, fill, outline=None, ow=5):
    d = ImageDraw.Draw(img)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=ow * S if outline else 1)


def thick_line(img, pts, color, width, closed=False):
    d = ImageDraw.Draw(img)
    line = smooth_open(pts) if not closed else smooth_closed(pts)
    if closed:
        line = line + [line[0]]
    d.line(line, fill=color, width=int(width * S), joint="curve")
    # round caps
    for (x, y) in (line[0], line[-1]):
        r = width * S / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def main():
    rng = random.Random(20261217)
    img = vgrad((250, 226, 188), (238, 190, 140))          # warm kitchen wall
    d = ImageDraw.Draw(img)

    # --- background: soft window glow, quiet tile hint, hanging ladle ---
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(box(-220, -260, 480, 440), fill=(255, 244, 205, 55))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              glow.filter(ImageFilter.GaussianBlur(90 * S // 3))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    for gx in range(0, 1025, 128):                          # faint wall tiles
        d.line([gx * S, 0, gx * S, 828 * S], fill=(243, 205, 162), width=2 * S)
    for gy in range(0, 829, 128):
        d.line([0, gy * S, W, gy * S], fill=(243, 205, 162), width=2 * S)
    # hanging ladle, upper right (one quiet prop)
    thick_line(img, [(905, 60), (905, 150)], (150, 105, 74), 7)
    ellipse(img, 905, 185, 34, 42, (196, 150, 104), INK, 4)
    ellipse(img, 905, 182, 22, 30, (222, 182, 132))
    # hanging whisk, upper left
    thick_line(img, [(112, 60), (112, 128)], (150, 105, 74), 7)
    for dx in (-26, -13, 0, 13, 26):
        thick_line(img, [(112, 128), (112 + dx, 185), (112, 228)], (178, 132, 92), 4)

    # --- wooden counter the tiny robot stands on ---
    counter = Image.new("RGB", (W, W))
    counter.paste(vgrad((196, 132, 84), (150, 94, 56)), (0, 0))
    cmask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(cmask).rectangle(box(0, 828, 1024, 1024), fill=255)
    img.paste(counter, (0, 0), cmask)
    d = ImageDraw.Draw(img)
    d.line([0, 828 * S, W, 828 * S], fill=(120, 74, 42), width=6 * S)
    for i, gy in enumerate((876, 928, 982)):                # plank seams
        d.line([0, gy * S, W, gy * S], fill=(166, 108, 66), width=3 * S)

    # ground shadow
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(box(250, 868, 800, 932), fill=(90, 50, 30, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              sh.filter(ImageFilter.GaussianBlur(18 * S // 3))).convert("RGB"), (0, 0))

    # flour sack, lower left (small, quiet)
    shape(img, [(96, 838), (92, 762), (120, 726), (196, 722), (226, 758), (228, 838)],
          (232, 204, 164), (198, 162, 116), ow=5)
    ellipse(img, 161, 726, 52, 20, FLOUR, INK, 4)           # flour mound
    ellipse(img, 148, 716, 30, 15, (255, 255, 252))
    thick_line(img, [(128, 792), (196, 792)], CORAL, 9)     # sack stripe
    # rolling pin, lower right
    thick_line(img, [(796, 886), (944, 854)], INK, 40)
    thick_line(img, [(796, 886), (944, 854)], (222, 172, 118), 32)
    thick_line(img, [(764, 893), (798, 886)], CORAL_D, 15)
    thick_line(img, [(942, 854), (976, 847)], CORAL_D, 15)

    # flour dust puddle under robot
    for cx, cy, rx, ry in [(470, 902, 150, 26), (600, 912, 110, 20), (370, 914, 80, 16)]:
        ellipse(img, cx, cy, rx, ry, (250, 240, 222))

    # ============================== ROBOT ==============================
    # leaning back a touch under the loaf: head left of feet.
    # legs (bent, wide stance, straining)
    thick_line(img, [(462, 800), (426, 840), (412, 862)], TEAL_D, 34)
    thick_line(img, [(590, 800), (630, 838), (646, 858)], TEAL_D, 34)
    # shoes (drawn over leg ends)
    shape(img, [(352, 888), (356, 856), (408, 844), (454, 858), (458, 888)],
          CORAL, CORAL_D, ow=5)
    shape(img, [(602, 884), (608, 852), (660, 842), (708, 854), (712, 884)],
          CORAL, CORAL_D, ow=5)
    ellipse(img, 398, 864, 26, 9, (255, 170, 150))
    ellipse(img, 652, 860, 26, 9, (255, 170, 150))

    # body: round cream belly
    body_mask = shape(img, [(512, 612), (626, 648), (652, 748), (604, 830),
                            (512, 850), (420, 830), (374, 748), (400, 648)],
                      CREAM, CREAM_SH, ow=6)
    shade(img, body_mask, 440, 680, 90, 120, (255, 255, 255), 90)
    shade(img, body_mask, 620, 800, 90, 110, (210, 170, 130), 70)
    # teal apron
    shape(img, [(452, 668), (574, 668), (606, 760), (574, 834), (452, 834),
                (420, 760)], TEAL, TEAL_D, ow=5)
    thick_line(img, [(452, 668), (512, 640), (574, 668)], TEAL_D, 10)  # apron strap
    # apron pocket + heart meter
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(472, 766, 554, 822), radius=14 * S,
                        fill=(240, 250, 248), outline=INK, width=4 * S)
    heart = [(512, 806), (488, 786), (486, 768), (500, 760), (512, 772),
             (524, 760), (538, 768), (536, 786)]
    d.polygon(smooth_closed(heart, 8), fill=CORAL)
    # neck scarf knot
    ellipse(img, 512, 640, 30, 22, CORAL, INK, 4)
    shape(img, [(492, 652), (516, 652), (508, 700), (488, 692)], CORAL, CORAL_D, ow=4)

    # arms raised overhead (drawn before loaf so hands tuck under it,
    # mittens redrawn after the loaf gripping its underside)
    thick_line(img, [(408, 676), (300, 566), (356, 414)], TEAL_D, 40)
    thick_line(img, [(408, 676), (300, 566), (356, 414)], TEAL, 26)
    thick_line(img, [(618, 676), (738, 580), (734, 470)], TEAL_D, 40)
    thick_line(img, [(618, 676), (738, 580), (734, 470)], TEAL, 26)
    ellipse(img, 408, 676, 34, 34, CREAM, INK, 5)           # shoulder joints
    ellipse(img, 618, 676, 34, 34, CREAM, INK, 5)
    ellipse(img, 408, 676, 13, 13, CORAL)
    ellipse(img, 618, 676, 13, 13, CORAL)

    # ear caps
    ellipse(img, 338, 540, 30, 46, TEAL, INK, 5)
    ellipse(img, 686, 540, 30, 46, TEAL, INK, 5)
    ellipse(img, 338, 540, 14, 26, CORAL)
    ellipse(img, 686, 540, 14, 26, CORAL)

    # head: big round cream dome
    head_mask = shape(img, [(512, 378), (640, 404), (686, 512), (648, 622),
                            (512, 660), (376, 622), (338, 512), (384, 404)],
                      CREAM, CREAM_SH, ow=6)
    shade(img, head_mask, 428, 440, 100, 90, (255, 255, 255), 100)
    shade(img, head_mask, 648, 610, 90, 90, (210, 170, 130), 60)

    # face plate
    shape(img, [(512, 420), (612, 446), (640, 534), (596, 616), (512, 636),
                (428, 616), (384, 534), (412, 446)],
          (52, 78, 98), FACE, ow=5)
    # huge eyes looking UP at the loaf, proud and earnest
    for ex in (462, 562):
        ellipse(img, ex, 516, 40, 52, (255, 255, 255))
        ellipse(img, ex, 498, 27, 36, (30, 42, 58))        # pupil high = looking up
        ellipse(img, ex - 9, 484, 10, 13, (255, 255, 255))  # sparkle
        ellipse(img, ex + 11, 512, 5, 7, (190, 230, 255))
    # raised proud brows
    thick_line(img, [(424, 456), (462, 440), (500, 454)], (255, 220, 170), 8)
    thick_line(img, [(524, 454), (562, 440), (600, 456)], (255, 220, 170), 8)
    # rosy cheek lights
    ellipse(img, 420, 576, 30, 19, PINK)
    ellipse(img, 604, 576, 30, 19, PINK)
    ellipse(img, 420, 576, 18, 11, (255, 182, 182))
    ellipse(img, 604, 576, 18, 11, (255, 182, 182))
    # proud open grin: smooth half-moon mouth with tongue
    d = ImageDraw.Draw(img)
    mouth = [(462, 574), (512, 590), (562, 574), (548, 616), (512, 630), (476, 616)]
    d.polygon(smooth_closed(mouth, 10), fill=(120, 52, 44))
    ellipse(img, 512, 612, 25, 11, (244, 130, 130))         # tongue
    thick_line(img, [(462, 574), (512, 590), (562, 574)], GLOW, 7)

    # flour handprint on the right cheek (over face plate edge)
    hx, hy = 622, 560
    ellipse(img, hx, hy + 14, 17, 20, FLOUR)
    for dx, dy, ln in [(-20, -16, 20), (-8, -26, 26), (5, -28, 28), (17, -20, 22), (24, 2, 16)]:
        thick_line(img, [(hx + dx * 0.4, hy), (hx + dx, hy + dy)], FLOUR, 10)

    # ============================== LOAF ==============================
    # hilariously lopsided: left side ballooned huge, right side slumped,
    # whole loaf leaning. Nearly as big as the robot: that is the joke.
    loaf_pts = [(362, 382), (332, 252), (428, 112), (558, 78), (652, 142),
                (700, 196), (762, 214), (802, 308), (772, 468), (702, 432),
                (566, 414), (442, 392)]
    loaf_mask = shape(img, loaf_pts, CRUST_L, CRUST_D, ow=7)
    shade(img, loaf_mask, 470, 160, 175, 100, (255, 220, 160), 110)
    shade(img, loaf_mask, 752, 430, 120, 85, (140, 78, 30), 90)
    shade(img, loaf_mask, 560, 398, 220, 38, (130, 70, 26), 75)
    # pale flour dusting across the top of the crust
    for cx, cy, rx, ry in [(478, 132, 110, 38), (612, 152, 78, 30), (724, 252, 55, 26)]:
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                      fill=(255, 246, 226, 120))
        layer = layer.filter(ImageFilter.GaussianBlur(14 * S // 3))
        from PIL import ImageChops
        layer.putalpha(ImageChops.multiply(layer.split()[3], loaf_mask))
        img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    # scored slashes (pale, opening like a grin) following the lean
    for pts in [[(414, 226), (504, 176), (596, 168)],
                [(452, 322), (556, 272), (652, 276)],
                [(680, 366), (732, 344), (766, 368)]]:
        thick_line(img, [(x, y + 7) for x, y in pts], CRUST_D, 17)
        thick_line(img, pts, (250, 226, 178), 15)
    # crust speckles
    d = ImageDraw.Draw(img)
    for _ in range(110):
        x, y = rng.uniform(330, 800), rng.uniform(95, 450)
        if loaf_mask.getpixel((int(x * S), int(y * S))) > 0:
            r = rng.uniform(1.6, 4.2)
            c = rng.choice([(176, 104, 44), (246, 198, 128), (255, 244, 220)])
            d.ellipse(box(x - r, y - r, x + r, y + r), fill=c)

    # chef hat, too big and askew, squashed down over one eye by the loaf
    shape(img, [(320, 448), (282, 392), (306, 338), (356, 318), (382, 272),
                (442, 276), (466, 326), (498, 360), (484, 428), (408, 456)],
          (255, 255, 252), (232, 224, 210), ow=6)
    shape(img, [(306, 452), (478, 414), (488, 452), (318, 492)],
          (255, 255, 252), (226, 216, 200), ow=5)           # hat band, tilted
    thick_line(img, [(344, 336), (356, 424)], (226, 216, 200), 8)
    thick_line(img, [(424, 322), (430, 410)], (226, 216, 200), 8)
    ellipse(img, 362, 308, 34, 20, (255, 255, 255))         # hat highlight

    # mittens gripping the underside (over the loaf's bottom edge)
    for mx, my in [(370, 400), (740, 478)]:
        ellipse(img, mx, my, 40, 34, CREAM, INK, 5)
        for fx in (-22, 0, 22):                              # finger bumps
            ellipse(img, mx + fx, my - 26, 13, 15, CREAM, INK, 4)
        ellipse(img, mx, my + 6, 24, 16, FLOUR)              # floury palms

    # steam curls rising off the loaf
    steam = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    for sx, sy, flip in [(470, 62, 1), (610, 48, -1), (720, 84, 1)]:
        pts = [(sx, sy + 40), (sx + 20 * flip, sy + 16), (sx - 7 * flip, sy - 7),
               (sx + 14 * flip, sy - 30)]
        d = ImageDraw.Draw(steam)
        line = smooth_open(pts)
        d.line(line, fill=(255, 252, 246, 190), width=11 * S, joint="curve")
        for (x, y) in (line[0], line[-1]):
            r = 11 * S / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 246, 190))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              steam.filter(ImageFilter.GaussianBlur(3 * S // 3))).convert("RGB"), (0, 0))

    # tremble arcs: the loaf is HEAVY and the little arms are shaking
    for pts in [[(246, 316), (228, 362), (246, 408)],
                [(838, 330), (858, 382), (838, 434)]]:
        thick_line(img, pts, (196, 140, 96), 8)

    # flour dusting on robot: speckles on head, shoulders, apron, hat
    d = ImageDraw.Draw(img)
    zones = [(560, 446, 110, 24, 14), (512, 700, 150, 130, 42),
             (360, 380, 80, 80, 24), (330, 560, 36, 130, 18), (700, 560, 36, 130, 18)]
    for cx, cy, rx, ry, n in zones:
        for _ in range(n):
            a, rr = rng.uniform(0, 6.283), math.sqrt(rng.random())
            x, y = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)
            r = rng.uniform(1.8, 5.0)
            d.ellipse(box(x - r, y - r, x + r, y + r), fill=FLOUR)
    # a few flour puffs drifting in the air
    for cx, cy, r in [(238, 470, 15), (806, 500, 18), (268, 640, 12), (780, 660, 13)]:
        layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(box(cx - r, cy - r, cx + r, cy + r),
                                      fill=(255, 252, 244, 150))
        img.paste(Image.alpha_composite(img.convert("RGBA"),
                  layer.filter(ImageFilter.GaussianBlur(8 * S // 3))).convert("RGB"), (0, 0))

    # gentle vignette
    vig = Image.new("L", (W, W), 0)
    ImageDraw.Draw(vig).ellipse(box(-260, -260, 1284, 1284), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120 * S // 3))
    dark = Image.new("RGB", (W, W), (120, 72, 44))
    img = Image.composite(img, Image.blend(img, dark, 0.22), vig)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(OUT, "PNG", optimize=True)
    print(OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
