"""gfx_signs.py: signs group (phase 8): Japanese lettering painted into scene art (gate plates, festival arch and
banners, stall boards, shop signs), EventMain/Event_00_NN0/1 and NormalMain/Bg_NN_NN0/1.

Each scene is two 128x256 8bpp linear files (..0 = x 0..127, ..1 = x 128..255 of a 256x256 picture; the DS is held
sideways, so the art is drawn rotated: glyph tops point left, text reads bottom to top). SCENES gives, per scene and
in scene coordinates, the labels in the order of the row's English (gfx/signs.tsv `en`, labels joined by " / ", "|"
breaks a line; both halves' rows carry the same English when a label crosses x = 128).

Per label:
  clear  rects (x, y, w, h) the old lettering is erased in and the English drawn in (nothing outside changes)
  plate  colour test for paintable pixels (sign surface and its lettering); others (hair, frames) stay as they are
  ink    colour test for the old lettering; those pixels (grown by `grow`) are rebuilt from the nearest clean plate
         pixels on both sides along `axis` ("x", "y", "xy" or a list of (dx, dy) directions), linear blend, so
         gradients and shading carry through;
         or, with `bg`, painted that flat colour (plain white banners); `wipe` rects (inside `clear`) count every
         plate pixel as ink (faded paint too close to the surface colour to tell apart)
  text   the English: centre (scene coords), rotate (90 = sideways like the art), size (or sizes, one per line),
         weight, fill (or fills, one per line), optional
         stroke/outline, shadow ((dx, dy) in upright text space, colour), shear (upright x shear per y, perspective),
         tilt (baseline drop per px of reading, glyphs kept upright: lettering along a slanted edge), quad (four
         scene points the text block's corners go to, TL TR BR BL: floor paint in perspective) and opacity,
         spacing (extra px between lines)
Changed pixels are mapped to the nearest colour among the palette indices the label's region used ("pool": "rect")
or the whole file used ("image"), so each file keeps its palette and size.
Colour tests are tuples, not code: ("lum<", n), ("lum>", n), ("sat<", n), ("near", (r, g, b), dist), ("any",),
("all", test, test..), ("not", test), ("or", test, test..), ("warm", n), ("violet", n), ("redder", n), ("green", n), ("ch>", i, n).
"""
from PIL import Image, ImageDraw

import gfx

STYLE = dict(pal=lambda path: path[:-6] + ".NCLR")  # Event_00_040.NCBR -> Event_00_04.NCLR

GREY_PLATE = ("all", ("sat<", 48), ("not", ("warm", 0)))  # cool greys: stone/metal plates and their lettering
PILLAR = ("or", ("sat<", 40), ("warm", 15))  # white pillar banner, its grey shading, red and grey lettering
PILLAR_INK = ("or", ("lum<", 190), ("warm", 15))
BUTTON = ("or", ("green", 40), ("all", ("sat<", 40), ("lum>", 190)))  # green tutorial button and its white text
BUTTON_INK = ("or", ("all", ("sat<", 40), ("lum>", 190)), ("lum<", 96))  # white text and its dark green edge
BUTTON_TEXT = dict(rotate=90, size=10, weight=800, fill=(255, 255, 255), stroke=1, outline=(0, 123, 65))
POINTER = dict(rotate=90, size=17, weight=900, fill=(255, 255, 139), stroke=2, outline=(230, 106, 24))  # コレ
LANTERN =("or", ("warm", 40), ("ch>", 1, 170))  # paper lantern, its white glyph and glow (not her dark hair)

SCENES = {
    # School gate stone plate 碧陽学(園) (the last kanji is behind Kurimu's hair), engraved grey on pale green-grey.
    "_Data/EventMain/Event_00_04": [dict(
        clear=[(76, 150, 28, 50), (72, 200, 32, 48)], plate=GREY_PLATE, ink=("lum<", 203), axis="xy", grow=1,
        text=dict(centre=(90, 199), rotate=90, size=12, weight=700, fill=(98, 115, 123),
                  shadow=((0, 1), (230, 238, 238)), spacing=0)),
    ],
    # Yakisoba stall: the big kraft board 焼きそ(ば) (brush, black), the menu boards ミックス / 全部入ってる! (orange
    # marker) and 碧陽風 400円, the price cards 大盛 5.. and イカ入り 4.. (cut by the picture edge; their digits stay),
    # and the lanterns ヤ キ [ソ behind her hair] バ, which keep the same reading in romaji. The pink stamp うまいよ
    # on the big board stays: only ~15 px of its inside is on the picture, too small for legible English.
    "_Data/EventMain/Event_00_07": [
        dict(clear=[(161, 0, 39, 66), (161, 66, 12, 7), (146, 27, 15, 47), (132, 27, 14, 25), (141, 52, 5, 12)],
             plate=("or", ("warm", 20), ("lum<", 130)),
             ink=("all", ("lum<", 140), ("not", ("violet", 10))), axis="xy", grow=1,
             text=dict(centre=(174, 34), rotate=90, size=13, weight=900, fill=(33, 24, 24))),
        dict(clear=[(148, 143, 33, 42)], plate=("or", ("warm", 20), ("lum<", 130)),
             ink=("or", ("lum<", 150), ("redder", 55)), axis="xy", grow=1,
             text=dict(centre=(164, 164), rotate=90, size=9, weight=900, spacing=1,
                       fills=[(82, 32, 24), (230, 123, 74)])),
        dict(clear=[(148, 199, 33, 42)], plate=("or", ("warm", 20), ("lum<", 130)), ink=("lum<", 150), axis="xy",
             grow=1, text=dict(centre=(164, 220), rotate=90, size=9, weight=900, spacing=1, fill=(82, 32, 24))),
        dict(clear=[(24, 0, 16, 32), (40, 11, 3, 21)], plate=("warm", 10),
             ink=("or", ("lum<", 150), ("all", ("ch>", 1, 180), ("redder", 30))),
             axis="xy", grow=1, text=dict(centre=(32, 17), rotate=90, size=8, weight=900, fill=(238, 197, 65),
                                          stroke=1, outline=(156, 115, 90))),
        dict(clear=[(56, 0, 16, 32)], plate=("warm", 10), ink=("lum<", 150), axis="xy", grow=1,
             text=dict(centre=(65, 17), rotate=90, size=8, weight=900, fill=(82, 32, 24))),
        dict(clear=[(34, 224, 32, 25)], plate=LANTERN, ink=("ch>", 1, 160), axis="xy", grow=1,
             text=dict(centre=(48, 236), rotate=90, size=11, weight=900, fill=(255, 246, 238))),
        dict(clear=[(34, 166, 32, 27)], plate=LANTERN, ink=("ch>", 1, 170), axis="xy", grow=1,
             text=dict(centre=(48, 179), rotate=90, size=11, weight=900, fill=(255, 246, 238))),
        dict(clear=[(36, 56, 32, 25)], plate=LANTERN, ink=("ch>", 1, 170), axis="xy", grow=1,
             text=dict(centre=(50, 68), rotate=90, size=11, weight=900, fill=(255, 246, 238))),
    ],
    # Drinks stall paper sign ジュース / 冷… (small) / 80円 in orange marker on cream paper.
    "_Data/EventMain/Event_00_09": [dict(
        clear=[(37, 200, 44, 40)], plate=("warm", 15), ink=("or", ("redder", 35), ("warm", 50)), axis="xy", grow=1,
        text=dict(centre=(58, 219), rotate=90, size=11, sizes=[11, 7, 13], weight=900, fill=(246, 115, 57),
                  spacing=1)),
    ],
    # Fujimi Shobo building: gold block letters 富士見書房 standing on the slanted roof edge (sky on one side, facade
    # on the other); rebuilt along the edge direction, the English drawn on the same slant.
    "_Data/EventMain/Event_00_13": [dict(
        clear=[(94, 40, 74, 180)], plate=("any",), ink=("warm", 50), axis=[(-0.3, 1)], grow=1,
        text=dict(centre=(126, 123), rotate=90, size=16, weight=900, fill=(222, 180, 90), tilt=0.31,
                  shadow=((1, 1), (131, 90, 16)))),
    ],
    # Tutorial overlays (the survey listed 220 as 富士見書房; that board is 130): a copy of the green Eye Contact /
    # Memo button (white text) with a yellow arrow pointing at it and コレ ("this") in yellow, orange outline.
    "_Data/EventMain/Event_00_22": [
        dict(clear=[(10, 17, 14, 87)], plate=BUTTON, ink=BUTTON_INK, axis="xy", grow=1,
             text=dict(BUTTON_TEXT, centre=(16, 60))),
        dict(clear=[(69, 28, 25, 46)], plate=("any",), ink=("warm", 60), axis="xy", grow=1,
             text=dict(POINTER, centre=(81, 51))),
    ],
    "_Data/EventMain/Event_00_23": [
        dict(clear=[(10, 194, 14, 30)], plate=BUTTON, ink=BUTTON_INK, axis="xy", grow=1,
             text=dict(BUTTON_TEXT, centre=(16, 209))),
        dict(clear=[(68, 196, 26, 52)], plate=("any",), ink=("warm", 60), axis="xy", grow=1,
             text=dict(POINTER, centre=(80, 222))),
    ],
    # Butler cafe board 執事喫(茶) (茶 is past the screen edge, x >= 192): white on purple between white scrollwork;
    # the butler's arm covers the first kanji. Crosses x = 128.
    "_Data/EventMain/Event_00_11": [dict(
        clear=[(112, 47, 48, 29), (160, 41, 40, 41)],
        plate=("or", ("violet", 12), ("all", ("sat<", 40), ("lum>", 100))),
        ink=("lum>", 93), axis="y", grow=1,
        text=dict(centre=(177, 61), rotate=90, size=11, weight=800, fill=(230, 230, 222), spacing=2)),
    ],
    # Festival corridor: 碧陽祭 painted white on the floor in perspective (碧 far, 祭 near; the chevron past it stays).
    # Crosses x = 128.
    "_Data/NormalMain/Bg_04_02": [dict(
        clear=[(118, 78, 58, 54)], plate=("sat<", 60), ink=("all", ("lum>", 188), ("sat<", 60)), axis="y", grow=1,
        wipe=[(120, 94, 36, 20)],
        text=dict(quad=[(132, 119), (132, 93), (175, 85), (175, 128)], size=40, weight=900, fill=(246, 255, 255),
                  spacing=4)),
    ],
    # Main gate arc 碧陽学園, chrome letters (white face, dark grey edge) on the copper band. Day.
    "_Data/NormalMain/Bg_10_00": [dict(
        clear=[(38, 106, 21, 112)], plate=("any",), ink=("or", ("not", ("warm", 30)), ("lum<", 170)), axis="x",
        grow=1,
        text=dict(centre=(48, 162), rotate=90, size=11, weight=800, fill=(238, 246, 246),
                  shadow=((1, 1), (74, 82, 90)))),
    ],
    # The same arc at sunset: pale faces and dark brown edges on an orange band.
    "_Data/NormalMain/Bg_10_01": [dict(
        # the band's own highlight is as pale as the letter faces: rebuild the whole rect along the band from the
        # band just past each end of it
        clear=[(39, 106, 19, 112)], plate=("any",), ink=("any",), axis="y", grow=0, edge=True, reach=120,
        text=dict(centre=(48, 162), rotate=90, size=11, weight=800, fill=(255, 238, 222),
                  shadow=((1, 1), (65, 41, 32)))),
    ],
    # Festival arch over the gate: banner 碧陽祭 in a blue flower frame, and on each pillar a white banner with red
    # 入口 then 碧陽祭 (the pillar labels cross x = 128; the English runs along the pillar, reading downwards).
    "_Data/NormalMain/Bg_10_02": [
        dict(clear=[(33, 99, 30, 111)], plate=("sat<", 40), ink=("lum<", 236), axis="xy", grow=1, bg=(255, 255, 255),
             text=dict(centre=(48, 155), rotate=90, size=14, weight=900, fill=(65, 74, 82), spacing=0)),
        dict(clear=[(84, 73, 74, 30)], plate=PILLAR, ink=PILLAR_INK, axis="y", grow=1, text=dict(centre=(122, 88), rotate=0, size=8, weight=900,
                               fills=[(197, 41, 49), (65, 74, 82), (65, 74, 82)], spacing=1)),
        dict(clear=[(86, 196, 72, 28)], plate=PILLAR, ink=PILLAR_INK, axis="y", grow=1, text=dict(centre=(123, 210), rotate=0, size=8, weight=900,
                               fills=[(197, 41, 49), (65, 74, 82), (65, 74, 82)], spacing=1)),
    ],
}


# --- colour tests -------------------------------------------------------------------------------------------------

def lum(c):
    return (c[0] * 299 + c[1] * 587 + c[2] * 114) // 1000


def test(t, c):
    k = t[0]
    if k == "lum<":
        return lum(c) < t[1]
    if k == "lum>":
        return lum(c) > t[1]
    if k == "sat<":
        return max(c) - min(c) < t[1]
    if k == "warm":  # red above blue by more than n (skin, hair, wood)
        return c[0] - c[2] > t[1]
    if k == "violet":  # blue above green by more than n (purple boards)
        return c[2] - c[1] > t[1]
    if k == "redder":  # red above green by more than n (orange/red marker on kraft board)
        return c[0] - c[1] > t[1]
    if k == "green":  # green above red by more than n (green buttons)
        return c[1] - c[0] > t[1]
    if k == "ch>":  # channel i (0 r, 1 g, 2 b) above n
        return c[t[1]] > t[2]
    if k == "near":
        return sum((a - b) ** 2 for a, b in zip(c, t[1])) <= t[2] ** 2
    if k == "any":
        return True
    if k == "all":
        return all(test(s, c) for s in t[1:])
    if k == "or":
        return any(test(s, c) for s in t[1:])
    if k == "not":
        return not test(t[1], c)
    raise ValueError(t)


# --- geometry -----------------------------------------------------------------------------------------------------

def half(path):
    """(scene prefix, x offset of this file in the scene)."""
    return path[:-6], int(path[-6]) * 128


def clip(r, ox, w=128, h=256):
    x, y, rw, rh = r
    x0, x1 = max(x - ox, 0), min(x - ox + rw, w)
    y0, y1 = max(y, 0), min(y + rh, h)
    return (x0, y0, x1 - x0, y1 - y0) if x1 > x0 and y1 > y0 else None


def labels(row):
    scene, ox = half(row["path"])
    texts = [t.strip() for t in row["en"].split(" / ")]
    labs = SCENES[scene]
    assert len(texts) == len(labs), f"{row['path']}: {len(texts)} texts for {len(labs)} labels"
    return [(lab, t) for lab, t in zip(labs, texts) if t]


def rects(row):
    _, ox = half(row["path"])
    out = []
    for lab, _ in labels(row):
        out += [c for c in (clip(r, ox) for r in lab["clear"]) if c]
    return out


# --- drawing ------------------------------------------------------------------------------------------------------

def text_image(text, t):
    """RGBA image of the label (rotated as on the art), tight to its ink."""
    lines = text.split("|")
    sizes = t.get("sizes", [t["size"]] * len(lines))
    fonts = [gfx.font(s, t["weight"]) for s in sizes]
    stroke = t.get("stroke", 0)
    tops = [sum(sizes[:i]) + i * t.get("spacing", 0) for i in range(len(lines))]
    widths = [f.getlength(s) for f, s in zip(fonts, lines)]
    pad = 8 + stroke
    W = int(max(widths)) + 2 * pad
    H = tops[-1] + sizes[-1] + 2 * pad
    shear = t.get("shear", 0)
    W += int(abs(shear) * H) + 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for layer in ("shadow", "main"):
        if layer == "shadow" and not t.get("shadow"):
            continue
        for i, s in enumerate(lines):
            (dx, dy), col = t["shadow"] if layer == "shadow" else ((0, 0), t["fills"][i] if "fills" in t else t["fill"])
            x = (W - widths[i]) / 2 + dx
            y = pad + tops[i] + dy
            kw = dict(stroke_width=stroke, stroke_fill=tuple(t["outline"]) + (255,)) if stroke and layer == "main" else {}
            d.text((x, y), s, font=fonts[i], fill=tuple(col) + (255,), **kw)
    if shear:
        im = im.transform(im.size, Image.AFFINE, (1, shear, -shear * H / 2, 0, 1, 0), resample=Image.BICUBIC)
    tilt = t.get("tilt", 0)
    if tilt:  # baseline drops tilt px per px of reading (perspective along a slanted edge), glyphs stay upright
        extra = int(abs(tilt) * W) + 2
        big = Image.new("RGBA", (W, H + extra), (0, 0, 0, 0))
        big.paste(im, (0, extra if tilt < 0 else 0))
        im = big.transform(big.size, Image.AFFINE, (1, 0, 0, -tilt, 1, 0), resample=Image.BICUBIC)
    if t.get("rotate") and not t.get("quad"):
        im = im.rotate(t["rotate"], expand=True, resample=Image.BICUBIC)
    return im.crop(im.getbbox())


def solve(m, v):
    """x with m x = v (Gaussian elimination, partial pivoting); m is n x n."""
    n = len(v)
    a = [list(map(float, r)) + [float(b)] for r, b in zip(m, v)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        a[c], a[p] = a[p], a[c]
        for r in range(n):
            if r != c:
                f = a[r][c] / a[c][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [a[r][n] / a[r][r] for r in range(n)]


def placed(text, t, ox):
    """(RGBA image, x, y): the label image and where its top-left goes in this file's pixels. With `quad` (scene
    coords of the text block's top-left, top-right, bottom-right, bottom-left), the block is warped onto it (floor
    paint in perspective); otherwise it is centred on `centre`."""
    im = text_image(text, t)
    if not t.get("quad"):
        cx, cy = t["centre"]
        return im, round(cx - ox - im.width / 2), round(cy - im.height / 2)
    src = [(0, 0), (im.width, 0), (im.width, im.height), (0, im.height)]
    m, v = [], []
    for (X, Y), (u, w) in zip(t["quad"], src):  # output (scene) -> input (text image)
        m.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y])
        v.append(u)
        m.append([0, 0, 0, X, Y, 1, -w * X, -w * Y])
        v.append(w)
    out = im.transform((256, 256), Image.PERSPECTIVE, solve(m, v), resample=Image.BICUBIC)
    if t.get("opacity", 1) < 1:
        out.putalpha(out.getchannel("A").point(lambda a: round(a * t["opacity"])))
    return out, -ox, 0


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    _, ox = half(row["path"])
    orig = [tuple(pal[v]) for v in vals]
    rgb = list(orig)
    out = list(vals)
    for lab, text in labels(row):
        rs = [c for c in (clip(r, ox, w, h) for r in lab["clear"]) if c]
        region = {(x, y) for x0, y0, rw, rh in rs for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)
                  if test(lab["plate"], orig[y * w + x])}
        ink = {p for p in region if test(lab["ink"], orig[p[1] * w + p[0]])}
        for r in lab.get("wipe", []):  # faint lettering too close to the surface colour: rebuild the whole rect
            c = clip(r, ox, w, h)
            if c:
                ink |= {(x, y) for y in range(c[1], c[1] + c[3]) for x in range(c[0], c[0] + c[2]) if (x, y) in region}
        for _ in range(lab.get("grow", 1)):
            ink |= {(x + dx, y + dy) for x, y in ink for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if (x + dx, y + dy) in region}
        if isinstance(lab["axis"], str):
            axes = [(1, 0)] * ("x" in lab["axis"]) + [(0, 1)] * ("y" in lab["axis"])
        else:  # direction vectors, e.g. along a slanted roof edge
            axes = list(lab["axis"])
        for x, y in ink:
            if lab.get("bg"):  # plain sign: the old ink becomes the sign colour
                rgb[y * w + x] = tuple(lab["bg"])
                continue
            ends = []
            for ax in axes:
                for sgn in (-1, 1):
                    for k in range(1, lab.get("reach", 48)):
                        q = (round(x + sgn * k * ax[0]), round(y + sgn * k * ax[1]))
                        if not (0 <= q[0] < w and 0 <= q[1] < h):
                            break
                        c = orig[q[1] * w + q[0]]
                        if not test(lab["plate"], c):
                            break
                        # `edge`: the first pixel past the clear rects is clean (lettering as pale as the surface)
                        if q not in ink and (q in region or not test(lab["ink"], c)
                                             or (lab.get("edge") and q not in region)):
                            ends.append((k, c))
                            break
            if ends:  # inverse-distance blend (two ends on one axis = linear interpolation)
                tot = sum(1 / k for k, _ in ends)
                rgb[y * w + x] = tuple(round(sum(c[n] / k for k, c in ends) / tot) for n in range(3))
        t = lab["text"]
        im, px, py = placed(text, t, ox)
        for j in range(im.height):
            for i in range(im.width):
                p = (px + i, py + j)
                if p not in region:
                    continue
                r, gg, b, a = im.getpixel((i, j))
                if a:
                    base = rgb[p[1] * w + p[0]]
                    rgb[p[1] * w + p[0]] = tuple(round((s * a + q * (255 - a)) / 255) for s, q in zip((r, gg, b), base))
        if lab.get("pool", "rect") == "image":
            used = sorted(set(vals))
        else:
            used = sorted({vals[y * w + x] for x, y in region})
        # the text colours always count (a label crossing x = 128 may have no red in this half's region)
        cols = list(t.get("fills", [t.get("fill")]))
        if t.get("shadow"):
            cols.append(t["shadow"][1])
        if t.get("stroke"):
            cols.append(t["outline"])
        used = sorted(set(used) | {min(range(1, len(pal)), key=lambda v: sum((a - b) ** 2 for a, b in zip(pal[v], c)))
                                   for c in cols if c})
        choices = [(v, pal[v]) for v in used]
        cache = {}
        for x, y in region:
            i = y * w + x
            if rgb[i] == orig[i]:
                continue
            c = rgb[i]
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((a - b) ** 2 for a, b in zip(vc[1], c)))[0]
            out[i] = cache[c]
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)
