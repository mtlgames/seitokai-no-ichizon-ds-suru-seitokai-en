"""gfx.py: redraw graphics text (phase 8). Reads gfx/<group>.tsv, draws the English into the original Nitro image in
palette-index space, writes the new file into the ROM (called by tools/build.py) and previews for review.

    python -X utf8 tools/gfx.py render [--group G]   -> gfx/out/<group>/<file>.png (English) + compare sheets
    python -X utf8 tools/gfx.py check  [--group G]   pixel diff outside each row's clear rect (exit 1 on any)

gfx/<group>.tsv columns: path (NitroFS RGCN file), jp (for reviewers), en (empty = keep the original; "|" forces a
line break, else the generator balances the lines). Each group has
a STYLE entry below: palette file, clear rect (x, y, w, h in the decoded image), fill and outline colours, font,
size range, rotation (90 = text reads bottom to top, glyph tops to the left, as the sideways-held DS shows it).
The English is drawn in RGB on the original's colours and every pixel of the clear rect is mapped to the nearest
colour among the palette indices the original rect used, so the file keeps its palette and size.
Fonts are OFL files under fonts/ (docs/fonts.md).
"""
import argparse
import csv
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import nitro_gfx  # noqa: E402

GFX = ROOT / "gfx"
FONT = ROOT / "fonts" / "Nunito[wght].ttf"

# One style per label class (graphics.md: one font and size per class).
STYLES = {
    # Chapter title cards, EventMain/Event_00_<NN>0.NCBR: 128x256 8bpp linear, white panel x 8..127, y 0..247;
    # the Japanese title is one vertical column at x 93..117, y 8..236 (pink, light outline).
    "chapter_cards": dict(
        pal=lambda path: path[:-6] + ".NCLR",  # Event_00_370.NCBR -> Event_00_37.NCLR
        rect=(66, 4, 58, 240), rotate=90, weight=900,
        fill=(246, 106, 106), outline=(238, 205, 213), stroke=1,
        sizes=(17, 12), lines=2, centre_x=105),
}


def rows(group):
    with open(GFX / f"{group}.tsv", encoding="utf-8", newline="") as fh:
        out = [r for r in csv.DictReader(fh, delimiter="\t")]
    for r in out:
        assert set(r) == {"path", "jp", "en"}, f"{group}.tsv: bad columns {sorted(r)}"
    return out


def style(group):
    """The group's style: STYLES[group], or STYLE from tools/gfx_<group>.py (a group module written by a graphics
    agent; it may also define redraw(data, pal, row) -> (new bytes, preview) to replace the shared drawing and
    rects(row) -> [(x, y, w, h)..] for the outside-diff check)."""
    if group in STYLES:
        return STYLES[group]
    mod = module(group)
    return mod.STYLE if mod else None


def module(group):
    import importlib
    if not (ROOT / "tools" / f"gfx_{group}.py").exists():
        return None
    return importlib.import_module(f"gfx_{group}")


def rects(group, row):
    mod = module(group)
    if mod and hasattr(mod, "rects"):
        return mod.rects(row)
    return [style(group)["rect"]]


def groups():
    """Every group with a gfx/<group>.tsv; env GFX_ONLY=a,b limits it (build while agents draw other groups)."""
    import os
    only = [g for g in os.environ.get("GFX_ONLY", "").split(",") if g]
    return sorted(p.stem for p in GFX.glob("*.tsv") if style(p.stem) and (not only or p.stem in only))


# --- RGCN pixels <-> index image ---------------------------------------------------------------------------------

def decode(data):
    """(index list, width, height, rgcn dict) of an RGCN file; linear and tiled, 4 and 8 bpp. A pixel stream that
    is not a whole number of rows (1 px for linear data, 8 for tiled) is zero-padded to one; encode drops the pad."""
    g = nitro_gfx.parse_rgcn(data)
    pix, bits = g["pix"], g["bits"]
    vals = [v for b in pix for v in ((b & 15, b >> 4) if bits == 4 else (b,))]
    w = g["w"] * 8 if g["w"] != 0xFFFF else 256
    vals += [0] * (-len(vals) % (w * (1 if g["linear"] else 8)))
    h = len(vals) // w
    if g["linear"]:
        return vals, w, h, g
    tw = w // 8
    out = [0] * len(vals)
    for t in range(len(vals) // 64):
        tx, ty = t % tw, t // tw
        for k in range(64):
            out[(ty * 8 + k // 8) * w + tx * 8 + k % 8] = vals[t * 64 + k]
    return out, w, h, g


def encode(data, vals, w, g):
    """The RGCN file with its pixel data replaced by vals (same layout as decode)."""
    if not g["linear"]:
        tw = w // 8
        tiled = [0] * len(vals)
        for t in range(len(vals) // 64):
            tx, ty = t % tw, t // tw
            for k in range(64):
                tiled[t * 64 + k] = vals[(ty * 8 + k // 8) * w + tx * 8 + k % 8]
        vals = tiled
    vals = vals[:len(g["pix"]) * (2 if g["bits"] == 4 else 1)]    # the pad decode added
    if g["bits"] == 4:
        raw = bytes(vals[i] | vals[i + 1] << 4 for i in range(0, len(vals), 2))
    else:
        raw = bytes(vals)
    assert len(raw) == len(g["pix"])
    blk = data.index(b"RAHC")
    off = struct.unpack_from("<I", data, blk + 8 + 0x14)[0]
    start = blk + 8 + off
    out = bytearray(data)
    out[start:start + len(raw)] = raw
    return bytes(out)


# --- drawing ------------------------------------------------------------------------------------------------------

def font(size, weight):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight])
    return f


def layout(text, st):
    """(font, lines) for the biggest size in st['sizes'] where text fits the rect in at most st['lines'] lines."""
    x, y, w, h = st["rect"]
    long_side, short_side = (h, w) if st["rotate"] in (90, 270) else (w, h)
    hi, lo = st["sizes"]
    for size in range(hi, lo - 1, -1):
        f = font(size, st["weight"])
        words = text.split(" ")
        for n in range(1, st["lines"] + 1):
            if "|" in text:  # explicit line breaks
                lines = text.split("|")
                if n < len(lines):
                    continue
            else:
                lines = split(words, n, f)
            widest = max(f.getlength(s) for s in lines) + 2 * st["stroke"] + 2
            tall = n * (size + 2) + 2 * st["stroke"]
            if widest <= long_side - 8 and tall <= short_side:
                return f, lines
    raise SystemExit(f"gfx: '{text}' does not fit {st['rect']} at {lo} px in {st['lines']} lines")


def split(words, n, f):
    """Split words into n lines with the shortest widest line."""
    if n == 1:
        return [" ".join(words)]
    best = None
    for i in range(1, len(words)):
        rest = split(words[i:], n - 1, f) if n - 1 < len(words[i:]) + 1 else [" ".join(words[i:])]
        cand = [" ".join(words[:i])] + rest
        key = max(f.getlength(s) for s in cand)
        if best is None or key < best[0]:
            best = (key, cand)
    return best[1] if best else [" ".join(words)]


def draw_text(text, st, size_wh):
    """RGBA image (unrotated) of the text, centred, each line centred."""
    f, lines = layout(text, st)
    lw, lh = size_wh
    im = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    asc, desc = f.getmetrics()
    step = f.size + 2
    top = (lh - (len(lines) - 1) * step - asc) // 2
    for i, s in enumerate(lines):
        tw = f.getlength(s)
        d.text(((lw - tw) / 2, top + i * step), s, font=f, fill=st["fill"] + (255,),
               stroke_width=st["stroke"], stroke_fill=st["outline"] + (255,))
    return im


def redraw(data, pal, row, st):
    """New file bytes and an RGB preview of the whole image."""
    vals, w, h, g = decode(data)
    x0, y0, rw, rh = st["rect"]
    used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)})
    bg = max(used, key=lambda v: sum(1 for j in range(rh) for i in range(rw) if vals[(y0 + j) * w + x0 + i] == v))
    rot = st["rotate"]
    tw, th = (rh, rw) if rot in (90, 270) else (rw, rh)
    txt = draw_text(row["en"], st, (tw, th))
    if rot:
        txt = txt.rotate(rot, expand=True)
    if st.get("centre_x") is not None:
        # keep the text centred on the original column, not on the clear rect
        bbox = txt.getbbox()
        if bbox:
            shift = st["centre_x"] - x0 - (bbox[0] + bbox[2]) // 2
            txt = txt.transform(txt.size, Image.AFFINE, (1, 0, -shift, 0, 1, 0))
    base = Image.new("RGBA", (rw, rh), pal[bg] + (255,))
    base.alpha_composite(txt)
    choices = [(v, pal[v]) for v in used]
    cache = {}
    out = list(vals)
    for j in range(rh):
        for i in range(rw):
            c = base.getpixel((i, j))[:3]
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((a - b) ** 2 for a, b in zip(vc[1], c)))[0]
            out[(y0 + j) * w + x0 + i] = cache[c]
    return encode(data, out, w, g), preview(out, w, h, pal)


def preview(vals, w, h, pal):
    im = Image.new("RGB", (w, h))
    im.putdata([pal[v] for v in vals])
    return im


# --- ROM side -----------------------------------------------------------------------------------------------------

def edits(get):
    """Yield (path, new bytes, preview, original preview, group) for every row with English. get(path) -> bytes."""
    for grp in groups():
        st = style(grp)
        mod = module(grp)
        for row in rows(grp):
            if not row["en"].strip():
                continue
            data = bytes(get(row["path"]))
            pal = nitro_gfx.parse_rlcn(bytes(get(st["pal"](row["path"]))))
            if mod and hasattr(mod, "redraw"):
                new, im = mod.redraw(data, pal, row)
            else:
                new, im = redraw(data, pal, row, st)
            vals, w, h, _ = decode(data)
            yield row["path"], new, im, preview(vals, w, h, pal), grp, row


def apply(rom, log=print):
    """Write every redrawn image into the unpacked ROM (tools/build.py apply_edits)."""
    n = 0
    for path, new, _, _, _, _ in edits(rom.getFileByName):
        fid = rom.filenames.idOf(path)
        assert len(new) == len(rom.files[fid]), path
        rom.files[fid] = new
        n += 1
    log(f"gfx: {n} images redrawn")


def files():
    """NitroFS paths the build may change for graphics (build.allowed_files)."""
    out = set()
    for grp in groups():
        out |= {r["path"] for r in rows(grp) if r["en"].strip()}
    return out


def orig_rom():
    import ndspy.rom
    from nds_ls import ROM
    return ndspy.rom.NintendoDSRom.fromFile(str(ROM))


def diff_outside(a, b, rs, w):
    """Pixels that differ outside every rect of rs (a list of (x, y, w, h))."""
    def inside(x, y):
        return any(x0 <= x < x0 + rw and y0 <= y < y0 + rh for x0, y0, rw, rh in rs)
    return [(i % w, i // w) for i, (p, q) in enumerate(zip(a, b)) if p != q and not inside(i % w, i // w)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["render", "check"])
    ap.add_argument("--group")
    a = ap.parse_args()
    rom = orig_rom()
    bad = 0
    for path, new, im, orig_im, grp, row in edits(rom.getFileByName):
        if a.group and grp != a.group:
            continue
        name = path.split("/")[-1]
        if a.cmd == "render":
            out = GFX / "out" / grp
            out.mkdir(parents=True, exist_ok=True)
            im.save(out / f"{name}.png")
            pair = Image.new("RGB", (im.width * 2 + 4, im.height), (40, 40, 40))
            pair.paste(orig_im, (0, 0))
            pair.paste(im, (im.width + 4, 0))
            pair.save(out / f"{name}.compare.png")
        else:
            old = decode(bytes(rom.getFileByName(path)))
            nv = decode(new)
            spill = diff_outside(old[0], nv[0], rects(grp, row), old[1])
            if spill:
                bad += 1
                print(f"{path}: {len(spill)} pixels changed outside the rect, first {spill[0]}")
    if a.cmd == "render":
        print(f"previews in {GFX / 'out'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
