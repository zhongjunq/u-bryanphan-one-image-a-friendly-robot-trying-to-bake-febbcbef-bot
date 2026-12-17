#!/usr/bin/env python3
"""Draw entry.png: a tiny flour-dusted kitchen robot proudly hoisting a
hilariously lopsided sourdough loaf overhead like a trophy.

Pure Pillow, rendered at 3x supersampling and downscaled to 1024x1024.
Deterministic (seeded randomness) so re-runs are byte-identical.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersampling factor
W = 1024 * S
rng = random.Random(20261217)

# ---------- palette ----------
INK      = (92, 58, 40)        # soft brown outline
WALL_TOP = (250, 231, 199)
WALL_BOT = (238, 199, 152)
ARCH     = (253, 240, 214)
COUNTER  = (196, 132, 84)
COUNTER_D = (164, 104, 62)
CREAM    = (255, 248, 234)
CREAM_SH = (240, 220, 192)
TEAL     = (43, 150, 148)
TEAL_D   = (28, 110, 112)
CORAL    = (244, 114, 92)
CORAL_D  = (214, 84, 66)
SCREEN   = (34, 58, 74)
SCREEN_L = (58, 92, 110)
CRUST_T  = (238, 178, 96)
CRUST_B  = (176, 106, 44)
CRUST_D  = (140, 78, 32)
SCORE    = (252, 231, 190)
FLOUR    = (255, 253, 247)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def vgrad(w, h, top, bottom):
    """Vertical gradient image (in final pixels, not scaled)."""
    strip = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255.0
        strip.putpixel((0, i), tuple(int(top[c] + (bottom[c] - top[c]) * t)
                                      for c in range(3)))
    return strip.resize((w, h))


def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def paste(base, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(sc(blur)))
    base.alpha_composite(lay)


def smooth_poly(points, samples=14):
    """Catmull-Rom through points (closed) -> smooth polygon point list."""
    p = points
    n = len(p)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def thick_line(d, points, width, fill):
    d.line(pts(points), fill=fill, width=int(sc(width)), joint="curve")
    r = width / 2
    for x, y in (points[0], points[-1]):
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def speckle(d, cx, cy, rx, ry, count, rmin, rmax, alpha, color=FLOUR):
    for _ in range(count):
        a = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.uniform(0, 1))
        x, y = cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
        r = rng.uniform(rmin, rmax)
        d.ellipse(box(x - r, y - r * 0.8, x + r, y + r * 0.8),
                  fill=color + (rng.randint(alpha // 2, alpha),))


# =====================================================================
def background(img):
    img.paste(vgrad(W, W, WALL_TOP, WALL_BOT), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # faint kitchen tiles
    for x in range(0, 1025, 128):
        d.line([(sc(x), 0), (sc(x), sc(830))], fill=(255, 255, 255, 46),
               width=int(sc(3)))
    for y in range(64, 831, 128):
        d.line([(0, sc(y)), (W, sc(y))], fill=(255, 255, 255, 46),
               width=int(sc(3)))
    # warm arch backdrop behind the hero
    arch = layer()
    ad = ImageDraw.Draw(arch)
    ad.rounded_rectangle(box(132, 56, 892, 900), radius=sc(380),
                         fill=ARCH + (255,))
    paste(img, arch)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(132, 56, 892, 900), radius=sc(380),
                        outline=(222, 178, 128, 160), width=int(sc(5)))
    # soft radial glow
    glow = layer()
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(112, 40, 912, 840), fill=(255, 246, 220, 120))
    paste(img, glow, blur=60)
    # hanging utensil silhouettes, very quiet
    d = ImageDraw.Draw(img, "RGBA")
    sil = (190, 140, 96, 110)
    thick_line(d, [(86, 150), (86, 268)], 10, sil)                 # ladle
    d.ellipse(box(58, 262, 114, 330), fill=sil)
    thick_line(d, [(940, 150), (940, 300)], 10, sil)               # spatula
    d.rounded_rectangle(box(908, 296, 972, 392), radius=sc(16), fill=sil)
    # counter
    d.rectangle(box(0, 828, 1024, 1024), fill=COUNTER + (255,))
    d.rectangle(box(0, 828, 1024, 852), fill=(222, 162, 108, 255))
    d.line([(0, sc(828)), (W, sc(828))], fill=INK + (120,),
           width=int(sc(4)))
    for y in (892, 950):
        d.line([(0, sc(y)), (W, sc(y))], fill=COUNTER_D + (140,),
                width=int(sc(4)))
    # ground shadow under robot
    sh = layer()
    sd = ImageDraw.Draw(sh)
    sd.ellipse(box(268, 820, 756, 892), fill=(90, 50, 26, 110))
    paste(img, sh, blur=14)


def props(img):
    """Flour sack (right) and rolling pin (left), kept small and quiet."""
    d = ImageDraw.Draw(img, "RGBA")
    # rolling pin, diagonal on the counter
    pin = Image.new("RGBA", (sc(330), sc(120)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin)
    pd.rounded_rectangle([sc(55), sc(34), sc(275), sc(86)], radius=sc(26),
                         fill=(233, 196, 148, 255), outline=INK + (255,),
                         width=int(sc(4)))
    for x0 in (8, 272):
        pd.rounded_rectangle([sc(x0), sc(48), sc(x0 + 50), sc(72)],
                             radius=sc(12), fill=CORAL + (255,),
                             outline=INK + (255,), width=int(sc(4)))
    pin = pin.rotate(14, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pin, (sc(28), sc(772)))
    # flour sack
    sack = [(806, 838), (796, 742), (822, 700), (872, 688), (918, 706),
            (934, 760), (928, 838)]
    d.polygon(pts(smooth_poly(sack, 8)), fill=(246, 232, 204, 255),
              outline=INK + (255,), width=int(sc(4)))
    d.ellipse(box(822, 676, 916, 716), fill=FLOUR + (255,),
              outline=INK + (255,), width=int(sc(4)))       # flour heap
    d.rounded_rectangle(box(836, 756, 904, 806), radius=sc(10),
                        fill=TEAL + (255,))                  # label patch
    # little wheat sprig on the label
    thick_line(d, [(870, 800), (870, 764)], 5, (255, 240, 200, 255))
    for dy in (0, 12, 24):
        thick_line(d, [(870, 776 + dy), (856, 764 + dy)], 5,
                   (255, 240, 200, 255))
        thick_line(d, [(870, 776 + dy), (884, 764 + dy)], 5,
                   (255, 240, 200, 255))
    d.rounded_rectangle(box(712, 848, 812, 972), radius=sc(10),
                        fill=(255, 250, 240, 255), outline=INK + (160,),
                        width=int(sc(4)))
    for tx in range(712, 812, 25):
        d.rectangle(box(tx, 848, tx + 12, 972), fill=TEAL + (120,))
    for ty in range(848, 972, 25):
        d.rectangle(box(712, ty, 812, ty + 12), fill=CORAL + (110,))
    d.rounded_rectangle(box(712, 848, 812, 972), radius=sc(10),
                        outline=INK + (160,), width=int(sc(4)))
    # spilled flour on the counter
    speckle(d, 150, 856, 110, 14, 60, 2, 6, 200)
    speckle(d, 862, 852, 90, 12, 50, 2, 6, 200)
    speckle(d, 512, 862, 210, 16, 70, 2, 7, 170)


def arms(img):
    """Short segmented arms reaching up outside the body silhouette."""
    d = ImageDraw.Draw(img, "RGBA")
    for side, (shoulder, elbow, hand) in enumerate([
            ((356, 700), (250, 562), (302, 402)),      # left
            ((668, 700), (776, 568), (706, 420))]):    # right
        # upper + forearm as tapered capsules (outline pass, then fill)
        for a, b, wdt in ((shoulder, elbow, 62), (elbow, hand, 54)):
            thick_line(d, [a, b], wdt + 10, INK + (255,))
            thick_line(d, [a, b], wdt, CREAM + (255,))
        # teal joint rings
        for cx, cy in (elbow,):
            d.ellipse(box(cx - 30, cy - 30, cx + 30, cy + 30),
                      fill=TEAL + (255,), outline=INK + (255,),
                      width=int(sc(4)))
            d.ellipse(box(cx - 11, cy - 11, cx + 11, cy + 11),
                      fill=CORAL + (255,))
        # shoulder cap
        sx, sy = shoulder
        d.ellipse(box(sx - 36, sy - 36, sx + 36, sy + 36),
                  fill=TEAL + (255,), outline=INK + (255,), width=int(sc(4)))
        d.ellipse(box(sx - 13, sy - 13, sx + 13, sy + 13),
                  fill=CORAL + (255,))


def loaf(img):
    """The joke: a sourdough loaf nearly as big as the robot, one side
    ballooned huge, the other slumped with a dent, leaning at a tilt."""
    lw, lh = 760, 470
    lay = Image.new("RGBA", (sc(lw), sc(lh)), (0, 0, 0, 0))
    shape = [(110, 388), (82, 292), (108, 188), (204, 92), (336, 42),
             (472, 60), (558, 132), (600, 192), (632, 216),   # dent
             (696, 272), (712, 348), (662, 402), (470, 436), (248, 426)]
    poly = smooth_poly(shape, 16)
    mask = Image.new("L", lay.size, 0)
    md = ImageDraw.Draw(mask)
    md.polygon(pts(poly), fill=255)
    grad = vgrad(lay.width, lay.height, CRUST_T, CRUST_B).convert("RGBA")
    lay.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(lay, "RGBA")
    # baked shading: dark base band + warm top-left highlight, clipped
    shade = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([sc(-60), sc(300), sc(820), sc(560)], fill=CRUST_D + (150,))
    sd.ellipse([sc(90), sc(10), sc(480), sc(250)], fill=(255, 214, 140, 130))
    sd.ellipse([sc(560), sc(180), sc(740), sc(420)], fill=CRUST_D + (90,))
    shade = shade.filter(ImageFilter.GaussianBlur(sc(26)))
    shade.putalpha(Image.composite(shade.getchannel("A"),
                                   Image.new("L", lay.size, 0), mask))
    lay.alpha_composite(shade)
    d = ImageDraw.Draw(lay, "RGBA")
    # flour dusting on the crust
    speckle(d, 330, 110, 220, 62, 80, 3, 8, 130)
    speckle(d, 620, 270, 90, 40, 40, 3, 7, 120)
    # scored slashes (shadow pass, then pale opening)
    slashes = [((228, 146), (322, 108)), ((262, 228), (378, 180)),
               ((326, 306), (446, 258)), ((606, 316), (668, 294))]
    for (x0, y0), (x1, y1) in slashes:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 16
        curve = [(x0 + (mx - x0) * t / 8 + (x1 - mx) * (t / 8) ** 2,
                  y0 + (my - y0) * t / 8 + (y1 - my) * (t / 8) ** 2)
                 for t in range(9)]
        thick_line(d, [(x, y + 7) for x, y in curve], 21, CRUST_D + (170,))
        thick_line(d, curve, 19, SCORE + (255,))
    # crust freckles
    speckle(d, 400, 250, 300, 150, 50, 2, 5, 100, color=(150, 88, 36))
    # outline
    d.line(pts(poly + [poly[0]]), fill=INK + (255,), width=int(sc(6)),
           joint="curve")
    lay = lay.rotate(9, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (sc(512) - lay.width // 2, sc(218) - lay.height // 2))


def hands(img):
    """Mitten hands gripping the loaf's underside, drawn over the crust."""
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, flip in ((302, 396, 1), (706, 414, -1)):
        d.ellipse(box(cx - 42, cy - 34, cx + 42, cy + 38),
                  fill=CREAM + (255,), outline=INK + (255,), width=int(sc(5)))
        for i in range(3):                       # stubby fingers over crust
            fx = cx + flip * (-24 + i * 24)
            d.rounded_rectangle(box(fx - 11, cy - 62, fx + 11, cy - 18),
                                radius=sc(11), fill=CREAM + (255,),
                                outline=INK + (255,), width=int(sc(4)))
        speckle(d, cx, cy, 30, 24, 22, 2, 5, 220)


def robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    # splayed coral shoes + stub legs (straining under the weight)
    for cx, ang in ((406, 7), (618, -7)):
        shoe = Image.new("RGBA", (sc(180), sc(120)), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shoe)
        sd.rounded_rectangle([sc(16), sc(22), sc(164), sc(96)], radius=sc(37),
                             fill=CORAL + (255,), outline=INK + (255,),
                             width=int(sc(5)))
        sd.rounded_rectangle([sc(16), sc(80), sc(164), sc(104)], radius=sc(12),
                             fill=CORAL_D + (255,), outline=INK + (255,),
                             width=int(sc(4)))
        sd.ellipse([sc(34), sc(34), sc(86), sc(58)],
                   fill=(255, 170, 150, 200))
        shoe = shoe.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(shoe, (sc(cx) - shoe.width // 2, sc(792)))
    d = ImageDraw.Draw(img, "RGBA")
    for cx in (438, 586):
        d.rounded_rectangle(box(cx - 26, 778, cx + 26, 834), radius=sc(18),
                            fill=TEAL_D + (255,), outline=INK + (255,),
                            width=int(sc(4)))
    # round enamel body, slightly squashed
    body = layer()
    bd = ImageDraw.Draw(body)
    bd.ellipse(box(316, 492, 708, 852), fill=CREAM + (255,))
    hi = layer()
    hd = ImageDraw.Draw(hi)
    hd.ellipse(box(352, 500, 620, 720), fill=(255, 255, 255, 150))
    hd.ellipse(box(380, 730, 700, 880), fill=CREAM_SH + (170,))
    paste(body, hi, blur=34)
    # clip shading to the body silhouette
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(316, 492, 708, 852), fill=255)
    body.putalpha(Image.composite(body.getchannel("A"),
                                  Image.new("L", (W, W), 0), mask))
    paste(img, body)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(316, 492, 708, 852), outline=INK + (255,), width=int(sc(6)))
    # ear caps
    for cx in (316, 708):
        d.ellipse(box(cx - 34, 606, cx + 34, 674), fill=CORAL + (255,),
                  outline=INK + (255,), width=int(sc(5)))
        d.ellipse(box(cx - 13, 627, cx + 13, 653), fill=TEAL_D + (255,))
    # teal apron with coral pocket
    apron = [(424, 722), (600, 722), (634, 822), (390, 822)]
    d.polygon(pts(smooth_poly(apron, 10)), fill=TEAL + (255,),
              outline=INK + (255,), width=int(sc(5)))
    thick_line(d, [(438, 724), (408, 664)], 16, TEAL + (255,))
    thick_line(d, [(586, 724), (616, 664)], 16, TEAL + (255,))
    d.rounded_rectangle(box(462, 776, 562, 832), radius=sc(14),
                        fill=CORAL + (255,), outline=INK + (255,),
                        width=int(sc(4)))
    thick_line(d, [(512, 824), (512, 790)], 6, (255, 240, 200, 255))
    for dy in (0, 11):
        thick_line(d, [(512, 802 + dy), (498, 792 + dy)], 6,
                   (255, 240, 200, 255))
        thick_line(d, [(512, 802 + dy), (526, 792 + dy)], 6,
                   (255, 240, 200, 255))
    for cx, cy in ((356, 742), (668, 742), (372, 800), (652, 800)):
        d.ellipse(box(cx - 8, cy - 8, cx + 8, cy + 8), fill=TEAL_D + (255,))
        d.ellipse(box(cx - 3, cy - 4, cx + 2, cy + 1),
                  fill=(255, 255, 255, 220))
    d.ellipse(box(498, 736, 526, 764), fill=CORAL + (255,),
              outline=INK + (255,), width=int(sc(4)))
    d.ellipse(box(504, 741, 514, 751), fill=(255, 200, 180, 255))
    # coral neckerchief knot
    d.polygon(pts([(470, 712), (554, 712), (512, 762)]), fill=CORAL + (255,),
              outline=INK + (255,), width=int(sc(4)))
    d.ellipse(box(494, 700, 530, 732), fill=CORAL_D + (255,),
              outline=INK + (255,), width=int(sc(4)))

    # ---- face screen ----
    scr = layer()
    sdd = ImageDraw.Draw(scr)
    sdd.rounded_rectangle(box(368, 532, 656, 728), radius=sc(96),
                          fill=SCREEN + (255,))
    gloss = layer()
    gd = ImageDraw.Draw(gloss)
    gd.ellipse(box(360, 500, 640, 640), fill=SCREEN_L + (150,))
    paste(scr, gloss, blur=30)
    smask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(smask).rounded_rectangle(box(368, 532, 656, 728),
                                            radius=sc(96), fill=255)
    scr.putalpha(Image.composite(scr.getchannel("A"),
                                 Image.new("L", (W, W), 0), smask))
    paste(img, scr)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box(368, 532, 656, 728), radius=sc(96),
                        outline=INK + (255,), width=int(sc(6)))
    # rosy cheek lights
    for cx in (404, 620):
        glow = layer()
        ImageDraw.Draw(glow).ellipse(box(cx - 30, 656, cx + 30, 702),
                                     fill=(255, 130, 110, 190))
        paste(img, glow, blur=10)
    d = ImageDraw.Draw(img, "RGBA")
    # huge eyes looking up at the loaf, proud and earnest
    for cx in (462, 562):
        d.ellipse(box(cx - 40, 578, cx + 40, 672), fill=(255, 255, 255, 255))
        d.ellipse(box(cx - 21, 578, cx + 21, 632), fill=(38, 34, 40, 255))
        d.ellipse(box(cx - 14, 584, cx + 2, 602), fill=(255, 255, 255, 255))
        d.ellipse(box(cx + 6, 606, cx + 16, 618), fill=(255, 255, 255, 220))
        # raised happy brow
        d.arc(box(cx - 42, 540, cx + 42, 596), start=200, end=340,
              fill=(255, 214, 150, 255), width=int(sc(9)))
    # small proud open smile
    d.pieslice(box(484, 664, 540, 720), start=15, end=165,
               fill=(255, 244, 224, 255))
    d.pieslice(box(498, 688, 526, 714), start=0, end=180, fill=CORAL + (255,))
    # flour handprint on the left cheek of the screen
    hx, hy = 398, 640
    d.ellipse(box(hx - 17, hy - 12, hx + 17, hy + 22), fill=FLOUR + (215,))
    for dx, dy, ln in ((-20, -26, 26), (-7, -34, 32), (7, -34, 30),
                       (19, -26, 24)):
        thick_line(d, [(hx + dx * 0.5, hy - 6), (hx + dx, hy - 6 - ln)],
                   11, FLOUR + (215,))

    # ---- too-big chef hat, askew ----
    hat = Image.new("RGBA", (sc(460), sc(300)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for cx, cy, r in ((120, 150, 78), (230, 108, 92), (340, 150, 78),
                      (175, 168, 80), (288, 168, 80)):
        hd.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)],
                   fill=(255, 253, 248, 255), outline=INK + (255,),
                   width=int(sc(5)))
    hd.rounded_rectangle([sc(84), sc(196), sc(376), sc(262)], radius=sc(26),
                         fill=(255, 250, 240, 255), outline=INK + (255,),
                         width=int(sc(5)))
    hd.line([(sc(110), sc(230)), (sc(350), sc(230))],
            fill=(232, 214, 190, 255), width=int(sc(6)))
    speckle(hd, 230, 130, 150, 70, 60, 2, 6, 200, color=(240, 228, 205))
    hat = hat.rotate(-11, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(hat, (sc(540) - hat.width // 2, sc(474) - hat.height // 2))

    # flour dusting over head/body/apron
    d = ImageDraw.Draw(img, "RGBA")
    speckle(d, 512, 540, 170, 46, 90, 2, 7, 230)
    speckle(d, 392, 760, 46, 70, 30, 2, 5, 170)
    speckle(d, 632, 760, 46, 70, 30, 2, 5, 170)
    speckle(d, 512, 800, 130, 40, 34, 2, 5, 150)


def finishing(img):
    d = ImageDraw.Draw(img, "RGBA")
    # steam curls rising off the loaf
    for cx, cy, flip in ((146, 128, 1), (884, 188, -1)):
        curl = [(cx + flip * 26 * math.sin(t / 9 * math.pi * 1.6),
                 cy + 74 - t * 8.2) for t in range(10)]
        thick_line(d, curl, 9, (255, 255, 255, 125))
    # proud little sparkles around the trophy loaf
    for cx, cy, r in ((140, 360, 24), (884, 392, 28), (818, 96, 18),
                      (214, 84, 16)):
        star = []
        for i in range(8):
            ang = i * math.pi / 4
            rr = r if i % 2 == 0 else r * 0.36
            star.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts(star), fill=(255, 196, 84, 235),
                  outline=(214, 150, 52, 255), width=int(sc(3)))
    # falling flour motes around the loaf
    speckle(d, 512, 330, 380, 190, 90, 2, 5, 150)
    # gentle vignette
    vig = layer()
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, 1284, 1284), fill=(120, 66, 30, 0))
    vig.putalpha(vig.getchannel("A"))
    ring = Image.new("L", (W, W), 0)
    rd = ImageDraw.Draw(ring)
    rd.ellipse(box(-180, -180, 1204, 1204), fill=255)
    ring = ring.filter(ImageFilter.GaussianBlur(sc(120)))
    dark = Image.new("RGBA", (W, W), (110, 58, 26, 255))
    dark.putalpha(ring.point(lambda a: int((255 - a) * 0.22)))
    img.alpha_composite(dark)


def main():
    img = Image.new("RGBA", (W, W), (255, 255, 255, 255))
    background(img)
    props(img)
    arms(img)
    robot(img)
    loaf(img)
    hands(img)
    finishing(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    out.save(path, optimize=True)
    print(path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
