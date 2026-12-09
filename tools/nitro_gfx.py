"""nitro_gfx.py: decode Nitro graphics (RGCN .NCGR/.NCBR tiles, RLCN .NCLR palettes, RCSN .NSCR screens) to PNG.

    python -X utf8 tools/nitro_gfx.py sweep OUTDIR [--filter SUBSTR] [--skip SUBSTR,..]   render every graphic
    python -X utf8 tools/nitro_gfx.py one PATH OUT.png [--pal PATH.NCLR] [--scr PATH.NSCR] [--cols N]

sweep writes OUTDIR/<path with / -> __>.png for each RGCN (as a screen when an NSCR with the same stem exists, else a
tile sheet), OUTDIR/index.tsv (path, png, mode, palette used, size) and prints every file it skipped and why.
Palette: the NCLR with the same stem, else the NCLR in the same folder with the longest common name prefix, else grey.
Formats (verified against the title screen and logo files, docs/re/graphics.md):
  RGCN 'RAHC' block: u16 h_tiles, u16 w_tiles, u32 bpp (3=4bpp, 4=8bpp), u32 mapping, u32 linear (0 tiled, 1 row-major),
  u32 data size, u32 data offset (from block+8). h/w = 0xFFFF when unknown (sprite sheets).
  RLCN 'TTLP' block: u32 bpp, u32 ext, u32 size, u32 offset (from block+8); BGR555 colours.
  RCSN 'NRCS' block: u16 w_px, u16 h_px, u32 info, u32 size, then u16 entries (tile 0-9, hflip 10, vflip 11, pal 12-15)."""
import os
import struct
import sys
from pathlib import Path

import ndspy.rom
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from nds_ls import ROM, walk  # noqa: E402


def blocks(data):
    """Yield (magic, body) for each block after the 16-byte Nitro header."""
    nblk = struct.unpack_from("<H", data, 0xE)[0]
    p = struct.unpack_from("<H", data, 0xC)[0]
    for _ in range(nblk):
        if p + 8 > len(data):
            return
        magic = data[p:p + 4].decode("latin1")
        size = struct.unpack_from("<I", data, p + 4)[0]
        yield magic, data[p + 8:p + size], p
        if size == 0:
            return
        p += size


def get_block(data, magic):
    for m, body, _ in blocks(data):
        if m == magic:
            return body
    raise ValueError(f"no {magic} block")


def parse_rgcn(data):
    b = get_block(data, "RAHC")
    h, w, bpp, mapping, linear, size, off = struct.unpack_from("<HHIIIII", b, 0)
    bits = {3: 4, 4: 8}.get(bpp)
    if bits is None:
        raise ValueError(f"bpp code {bpp}")
    pix = b[off:off + size]
    return dict(h=h, w=w, bits=bits, mapping=mapping, linear=linear, pix=pix)


def parse_rlcn(data):
    b = get_block(data, "TTLP")
    bpp, ext, size, off = struct.unpack_from("<IIII", b, 0)
    raw = b[off:off + size]
    cols = []
    for i in range(0, len(raw) - 1, 2):
        c = struct.unpack_from("<H", raw, i)[0]
        cols.append(((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31))
    return cols


def parse_rcsn(data):
    b = get_block(data, "NRCS")
    w, h, info, size = struct.unpack_from("<HHII", b, 0)
    ents = struct.unpack_from(f"<{size // 2}H", b, 12)
    return w, h, ents


def tile_pixels(g):
    """List of 64-index tiles (tiled) or None for linear data."""
    pix, bits = g["pix"], g["bits"]
    per = 32 if bits == 4 else 64
    out = []
    for t in range(len(pix) // per):
        raw = pix[t * per:(t + 1) * per]
        if bits == 4:
            out.append([v for byte in raw for v in (byte & 15, byte >> 4)])
        else:
            out.append(list(raw))
    return out


def grey(bits):
    n = 1 << bits
    return [(i * 255 // (n - 1),) * 3 for i in range(n)]


def render_tiles(g, pal, cols=None, palidx=0):
    bits = g["bits"]
    n = 1 << bits
    sub = pal[palidx * n:(palidx + 1) * n] if pal and len(pal) >= (palidx + 1) * n else (pal[:n] if pal else None)
    if not sub or len(sub) < n:
        sub = (sub or []) + grey(bits)[len(sub or []):]
    if g["linear"]:
        w_px = (g["w"] * 8) if g["w"] not in (0, 0xFFFF) else 256
        vals = tile_pixels(dict(g, linear=0))  # same nibble order, just row-major
        flat = [v for t in vals for v in t]
        h_px = max(1, len(flat) // w_px)
        img = Image.new("RGB", (w_px, h_px))
        img.putdata([sub[v] for v in flat[:w_px * h_px]])
        return img
    tiles = tile_pixels(g)
    if not tiles:
        raise ValueError("no tiles")
    if cols is None:
        cols = g["w"] if g["w"] not in (0, 0xFFFF) and g["w"] * max(g["h"], 1) <= len(tiles) * 2 else 32
    rows = (len(tiles) + cols - 1) // cols
    img = Image.new("RGB", (cols * 8, rows * 8))
    px = img.load()
    for i, t in enumerate(tiles):
        ox, oy = i % cols * 8, i // cols * 8
        for j, v in enumerate(t):
            px[ox + j % 8, oy + j // 8] = sub[v]
    return img


def render_screen(g, pal, scr):
    w, h, ents = scr
    tiles = tile_pixels(g)
    n = 1 << g["bits"]
    img = Image.new("RGB", (w, h))
    px = img.load()
    tw = w // 8
    for i, e in enumerate(ents[:tw * (h // 8)]):
        t, hf, vf, p = e & 0x3FF, e >> 10 & 1, e >> 11 & 1, e >> 12
        if t >= len(tiles):
            continue
        sub = pal[p * n:(p + 1) * n] if g["bits"] == 4 else pal[:256]
        if len(sub) < n:
            sub = sub + grey(g["bits"])[len(sub):]
        ox, oy = i % tw * 8, i // tw * 8
        for j, v in enumerate(tiles[t]):
            x, y = j % 8, j // 8
            if hf:
                x = 7 - x
            if vf:
                y = 7 - y
            px[ox + x, oy + y] = sub[v]
    return img


OBJ_SIZES = {0: [(8, 8), (16, 16), (32, 32), (64, 64)], 1: [(16, 8), (32, 8), (32, 16), (64, 32)],
             2: [(8, 16), (8, 32), (16, 32), (32, 64)]}


def parse_recn(data):
    """Cells of an RECN (.NCER): list of lists of OAM dicts (x, y, w, h, tile, hf, vf, pal, bpp8)."""
    b = get_block(data, "KBEC")
    n, ext, off, mapping = struct.unpack_from("<HHII", b, 0)
    esz = 16 if ext == 1 else 8
    cells_at = off
    oam_base = cells_at + n * esz
    cells = []
    for i in range(n):
        cnt, attr, ooff = struct.unpack_from("<HHI", b, cells_at + i * esz)
        objs = []
        for k in range(cnt):
            a0, a1, a2 = struct.unpack_from("<HHH", b, oam_base + ooff + k * 6)
            y = a0 & 0xFF
            y = y - 256 if y >= 128 else y
            x = a1 & 0x1FF
            x = x - 512 if x >= 256 else x
            shape, size = a0 >> 14, a1 >> 14
            if shape == 3:
                continue
            w, h = OBJ_SIZES[shape][size]
            objs.append(dict(x=x, y=y, w=w, h=h, tile=a2 & 0x3FF, hf=a1 >> 12 & 1, vf=a1 >> 13 & 1, pal=a2 >> 12,
                             bpp8=a0 >> 13 & 1))
        cells.append(objs)
    return cells, mapping


def render_cells(g, pal, cells, mapping):
    """All cells of a bank side by side (each cropped to its OBJs), 1D-mapped tiles; unit from the RGCN mapping."""
    unit = 32 << (g["mapping"] >> 20 & 3) if g["mapping"] & 0x10 else 32
    raw, bits = g["pix"], g["bits"]
    n = 1 << bits
    tsz = 32 if bits == 4 else 64
    imgs = []
    for objs in cells:
        if not objs:
            continue
        x0 = min(o["x"] for o in objs)
        y0 = min(o["y"] for o in objs)
        x1 = max(o["x"] + o["w"] for o in objs)
        y1 = max(o["y"] + o["h"] for o in objs)
        img = Image.new("RGB", (x1 - x0, y1 - y0), (40, 40, 40))
        px = img.load()
        for o in objs:
            sub = pal[o["pal"] * n:(o["pal"] + 1) * n] if (pal and bits == 4) else (pal or [])[:256]
            if len(sub) < n:
                sub = list(sub) + grey(bits)[len(sub):]
            base = o["tile"] * unit
            tw = o["w"] // 8
            for ti in range(tw * (o["h"] // 8)):
                t = raw[base + ti * tsz: base + (ti + 1) * tsz]
                if len(t) < tsz:
                    break
                vals = [v for byte in t for v in (byte & 15, byte >> 4)] if bits == 4 else list(t)
                tx, ty = ti % tw * 8, ti // tw * 8
                for j, v in enumerate(vals):
                    if g["linear"]:  # pixels row-major across the whole OBJ, not per 8x8 tile
                        k = ti * 64 + j
                        x, y = k % o["w"], k // o["w"]
                    else:
                        x, y = tx + j % 8, ty + j // 8
                    if o["hf"]:
                        x = o["w"] - 1 - x
                    if o["vf"]:
                        y = o["h"] - 1 - y
                    if v:
                        px[o["x"] - x0 + x, o["y"] - y0 + y] = sub[v]
        imgs.append(img)
    if not imgs:
        raise ValueError("no cells")
    width = max(256, max(i.width for i in imgs))
    rows, cur, x, rh = [], [], 0, 0
    for im in imgs:
        if x + im.width > width and cur:
            rows.append((cur, rh))
            cur, x, rh = [], 0, 0
        cur.append((x, im))
        x += im.width + 2
        rh = max(rh, im.height)
    rows.append((cur, rh))
    sheet = Image.new("RGB", (width, sum(r[1] + 2 for r in rows)), (255, 0, 255))
    y = 0
    for cur, rh in rows:
        for x, im in cur:
            sheet.paste(im, (x, y))
        y += rh + 2
    return sheet


def stem(p):
    return p.rsplit(".", 1)[0]


def pick(paths, target, ext):
    same = stem(target) + ext
    if same in paths:
        return same
    folder = target.rsplit("/", 1)[0]
    cands = [p for p in paths if p.endswith(ext) and p.rsplit("/", 1)[0] == folder]
    if not cands:
        return None
    return max(cands, key=lambda c: len(os.path.commonprefix([c, target])))


def sweep(out, flt, skip):
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    files = {p: rom.files[f] for f, p in walk(rom.filenames)}
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for path, data in files.items():
        if flt and flt not in path:
            continue
        if any(s and s in path for s in skip):
            continue
        if data[:4] != b"RGCN":
            continue
        try:
            g = parse_rgcn(data)
            pal_path = pick(files, path, ".NCLR")
            pal = parse_rlcn(files[pal_path]) if pal_path else None
            scr_path = stem(path) + ".NSCR"
            cer_path = stem(path) + ".NCER"
            mode = "tiles"
            if cer_path in files and g["w"] == 0xFFFF:
                img = render_cells(g, pal, *parse_recn(files[cer_path]))
                mode = "cells"
            elif scr_path in files and not g["linear"]:
                img = render_screen(g, pal or grey(g["bits"]) * 16, parse_rcsn(files[scr_path]))
                mode = "screen"
            else:
                img = render_tiles(g, pal)
                mode = "linear" if g["linear"] else "tiles"
            name = path.replace("/", "__") + ".png"
            img.save(out / name)
            rows.append(f"{path}\t{name}\t{mode}\t{pal_path or 'grey'}\t{img.width}x{img.height}")
        except Exception as e:  # report, never drop silently
            print(f"SKIP {path}: {e}")
    (out / "index.tsv").write_text("path\tpng\tmode\tpalette\tsize\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} rendered -> {out}")


def main():
    cmd = sys.argv[1]
    opt = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d  # noqa: E731
    if cmd == "sweep":
        sweep(Path(sys.argv[2]), opt("--filter"), (opt("--skip") or "").split(","))
    elif cmd == "one":
        rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
        g = parse_rgcn(rom.getFileByName(sys.argv[2]))
        pal = parse_rlcn(rom.getFileByName(opt("--pal"))) if opt("--pal") else None
        if opt("--scr"):
            img = render_screen(g, pal, parse_rcsn(rom.getFileByName(opt("--scr"))))
        else:
            img = render_tiles(g, pal, int(opt("--cols")) if opt("--cols") else None)
        img.save(sys.argv[3])
        print(img.size)


if __name__ == "__main__":
    main()
