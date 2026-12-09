"""gfx_sheets.py: pack the renders from `nitro_gfx.py sweep` into numbered contact pages for the graphics-text survey.

    python -X utf8 tools/gfx_sheets.py work/gfx work/gfx_pages [--w 1024 --h 1024]
Each render is pasted 1:1 (shrunk only if wider/taller than the page) with its number drawn above it; renders larger
than a page get a page of their own. Writes pages/page_NNN.png and pages/pages.tsv (page, number, path, size)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    W = int(sys.argv[sys.argv.index("--w") + 1]) if "--w" in sys.argv else 1024
    H = int(sys.argv[sys.argv.index("--h") + 1]) if "--h" in sys.argv else 1024
    out.mkdir(parents=True, exist_ok=True)
    rows = [line.split("\t") for line in (src / "index.tsv").read_text(encoding="utf-8").splitlines()[1:] if line]
    pages, page, x, y, rowh, num = [], None, 0, 0, 0, 0
    listing = []

    def flush():
        nonlocal page
        if page is not None:
            page.save(out / f"page_{len(pages):03d}.png")
            pages.append(1)
        page = None

    for path, png, mode, pal, size in rows:
        im = Image.open(src / png).convert("RGB")
        if im.width > W or im.height > H - 12:
            s = min(W / im.width, (H - 12) / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
        if page is None:
            page, x, y, rowh = Image.new("RGB", (W, H), (255, 0, 255)), 0, 0, 0
        if x + im.width > W:
            x, y, rowh = 0, y + rowh + 14, 0
        if y + im.height + 12 > H:
            flush()
            page, x, y, rowh = Image.new("RGB", (W, H), (255, 0, 255)), 0, 0, 0
        d = ImageDraw.Draw(page)
        d.rectangle([x, y, x + max(28, im.width) - 1, y + 11], fill=(0, 0, 0))
        d.text((x + 2, y), f"#{num}", fill=(255, 255, 0))
        page.paste(im, (x, y + 12))
        listing.append(f"{len(pages):03d}\t{num}\t{path}\t{size}")
        num += 1
        x += max(im.width, 30) + 4
        rowh = max(rowh, im.height + 12)
    flush()
    (out / "pages.tsv").write_text("page\tnum\tpath\tsize\n" + "\n".join(listing) + "\n", encoding="utf-8")
    print(f"{len(pages)} pages, {num} renders -> {out}")


if __name__ == "__main__":
    main()
