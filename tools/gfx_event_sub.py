"""Graphics group event_sub: the "☆<name>のおねがい☆" title over each heroine's request screen.

EventSub/Event_00_32..36.NCGR: 256x192 8bpp tiled, identity NSCR (tile i at screen tile i), so the decoded image is the
screen. Title: white fill, 3 px outline in the screen's dark colour, at about x 22..236, y 17..43, on a diagonal check
pattern (period 17 px in x and y, ~2.5 % pixel noise) with the character's hair (and Mafuyu's bow, 35) touching or
showing between the glyphs. The two ☆ stay; only the text between them is redrawn:
1. glyph mask: inside the rect, every pixel that cannot reach the rect border without crossing the outline colour
   (glyph fill and outline), grown by 1 px for the antialiased rim;
2. fill: a masked pixel takes the background of its nearest unmasked pixel: the check pattern (a 17x17 tile voted
   from clean pattern areas) if that pixel is pattern, else that art pixel's own value (hair, bow);
3. the English is drawn in RGB on the result and mapped to the indices the rect used.
"""
import sys
from collections import Counter, deque
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

STYLE = dict(pal=lambda path: path[:-5] + ".NCLR",
             rect=(16, 12, 228, 38),      # the whole title, y 12..49; the ☆ are cut out of the mask (STAR_CUT)
             weight=900, sizes=(15, 15), stroke=2, fill=(255, 255, 255), centre_y=33)
STAR_CUT = ((36, 52), (204, 222))  # the column of least glyph ink in each range = where a ☆ meets the text
ART_MIN = 12   # px: smaller off-pattern patches are pattern noise
GROW = 7      # px the art below (hair) may grow up into the cleared text
PERIOD = 17
CLEAN = [(10, 60, 50, 182), (206, 60, 246, 182)]   # pattern-only areas (x0, y0, x1, y1) to vote the tile from


def tile(vals, w):
    votes = {}
    for x0, y0, x1, y1 in CLEAN:
        for y in range(y0, y1):
            for x in range(x0, x1):
                votes.setdefault((x % PERIOD, y % PERIOD), Counter())[vals[y * w + x]] += 1
    return {k: c.most_common(1)[0][0] for k, c in votes.items()}


def outline_index(vals, w, pal, t):
    """The commonest index in the rect darker than every pattern colour (the title's outline)."""
    x0, y0, rw, rh = STYLE["rect"]
    lum = lambda v: sum(pal[v])  # noqa: E731
    floor = min(lum(v) for v in t.values())
    c = Counter(vals[y * w + x] for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)
                if lum(vals[y * w + x]) < floor)
    return c.most_common(1)[0][0]


def glyph_mask(vals, w, pal, t):
    x0, y0, rw, rh = STYLE["rect"]
    oc = pal[outline_index(vals, w, pal, t)]
    near = lambda v: sum((a - b) ** 2 for a, b in zip(pal[v], oc)) < 40 ** 2  # noqa: E731
    wall = {(x, y) for y in range(y0, y0 + rh) for x in range(x0, x0 + rw) if near(vals[y * w + x])}
    seen = set()
    todo = deque((x, y) for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)
                 if (x in (x0, x0 + rw - 1) or y in (y0, y0 + rh - 1)) and (x, y) not in wall)
    seen.update(todo)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if x0 <= q[0] < x0 + rw and y0 <= q[1] < y0 + rh and q not in seen and q not in wall:
                seen.add(q)
                todo.append(q)
    inside = {(x, y) for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)} - seen
    grown = set(inside)
    for x, y in inside:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if x0 <= q[0] < x0 + rw and y0 <= q[1] < y0 + rh:
                    grown.add(q)
    # keep the ☆: cut at the column of least ink between each star and the text
    cols = Counter(x for x, _ in grown)
    left = min(range(*STAR_CUT[0]), key=lambda x: (cols[x], -x))
    right = min(range(*STAR_CUT[1]), key=lambda x: (cols[x], x))
    return {(x, y) for x, y in grown if left < x < right}, (left, right)


def cleaned(vals, w, pal):
    """({(x, y): index} for the rect with the Japanese removed, mask, (left cut, right cut))."""
    x0, y0, rw, rh = STYLE["rect"]
    t = tile(vals, w)
    mask, cuts = glyph_mask(vals, w, pal, t)
    pattern = set(t.values())
    V = lambda p: vals[p[1] * w + p[0]]  # noqa: E731
    T = lambda p: t[(p[0] % PERIOD, p[1] % PERIOD)]  # noqa: E731
    out = {(x, y): V((x, y)) for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)}
    # art = unmasked non-pattern pixels in 8-connected patches of >= ART_MIN px between the ☆ (hair, bow); stray
    # noise pixels are single
    y1 = y0 + rh
    off = lambda p: V(p) != T(p) and V(p) not in pattern  # noqa: E731
    cand = {(x, y) for x in range(cuts[0] + 1, cuts[1]) for y in range(y0, y1 + 8)
            if (x, y) not in mask and off((x, y))}
    art = set()
    left = set(cand)
    while left:
        comp = {left.pop()}
        todo = deque(comp)
        while todo:
            x, y = todo.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if q in left:
                        left.discard(q)
                        comp.add(q)
                        todo.append(q)
        if len(comp) >= ART_MIN:
            art |= comp
    # each masked pixel looks up and down its column to the nearest unmasked pixel: art on both sides (a bow loop
    # behind the text) -> the nearer one's value; art only below (hair) -> grown up at most GROW px; else the pattern
    for x, y in mask:
        up = next((x, j) for j in range(y - 1, -1, -1) if (x, j) not in mask)
        dn = next((x, j) for j in range(y + 1, 192) if (x, j) not in mask)
        if up in art and dn in art:
            out[(x, y)] = V(up) if y - up[1] <= dn[1] - y else V(dn)
        elif dn in art and dn[1] - y <= GROW:
            out[(x, y)] = V(dn)
        elif up in art and y - up[1] <= GROW:
            out[(x, y)] = V(up)
        else:
            out[(x, y)] = T((x, y))
    return out, mask, cuts


def redraw(data, pal, row):
    st = STYLE
    vals, w, h, g = gfx.decode(data)
    x0, y0, rw, rh = st["rect"]
    clean, _, (left, right) = cleaned(vals, w, pal)
    t = tile(vals, w)
    outline = pal[outline_index(vals, w, pal, t)]
    room = right - left - 1
    for size in range(st["sizes"][0], st["sizes"][1] - 1, -1):
        f = gfx.font(size, st["weight"])
        if f.getlength(row["en"]) + 2 * st["stroke"] <= room:
            break
    else:
        raise SystemExit(f"event_sub: '{row['en']}' does not fit {room} px at {st['sizes'][1]}")
    txt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text(((left + right) / 2, st["centre_y"]), row["en"], font=f, fill=st["fill"] + (255,),
                             anchor="mm", stroke_width=st["stroke"], stroke_fill=outline + (255,))
    ink = txt.getbbox()
    assert ink[0] > left and ink[2] <= right and ink[1] >= y0 and ink[3] <= y0 + rh, (ink, left, right)
    used = sorted(set(clean.values()) | {vals[y * w + x] for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)})
    choices = [(v, pal[v]) for v in used]
    cache = {}
    out = list(vals)
    for (x, y), v in clean.items():
        a = txt.getpixel((x, y))
        if a[3] == 0:
            out[y * w + x] = v
            continue
        c = tuple(round((p * a[3] + q * (255 - a[3])) / 255) for p, q in zip(a[:3], pal[v]))
        if c not in cache:
            cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
        out[y * w + x] = cache[c]
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)
