"""gfx_seen.py: find the tour frames that show a redrawn picture (phase 8 "seen in game" proof for graphics groups).

    python -X utf8 tools/gfx_seen.py TOURDIR/<scene> GROUP PREFIX [--out PNG]

PREFIX is the picture's file prefix as gfx/out/<GROUP>/ names it, e.g. Event_00_07 (both halves ..0/..1 of a
256x256 picture are joined, then turned upright as the game shows it) or Bg_10_02. Every t*.png of the scene is
compared with the English preview at each vertical offset on each screen (shots are 256x384, top screen first; the
picture shows a 256x192 window of its 256x256; only the top 112 rows count, above the message box). Prints the best frame, screen, offset and mean abs difference per channel (under ~6 = the same picture),
and with --out writes that frame's screen beside the matching window of the original art, 2x, for review.
Reads only files under the repo; no emulator.
"""
import argparse
import glob
import os

from PIL import Image, ImageChops, ImageStat


def art(group, prefix, which):
    """the 256x256 picture: which = 1 for the English preview half of the compare sheet, 0 for the original"""
    out = Image.new("RGB", (256, 256))
    for h in "01":
        p = f"gfx/out/{group}/{prefix}{h}.NCBR.compare.png"
        if os.path.exists(p):
            c = Image.open(p).convert("RGB")
            out.paste(c.crop((132, 0, 260, 256)) if which else c.crop((0, 0, 128, 256)), (int(h) * 128, 0))
    return out.rotate(-90)  # the files are stored sideways; the game shows them upright


def best(scene, pic):
    """compare the top TOP rows of each screen (the message box covers the bottom of a script scene)"""
    small = pic.resize((64, 64))
    res = None
    for f in sorted(glob.glob(os.path.join(scene, "t*.png"))):
        shot = Image.open(f).convert("RGB")
        for s in range(shot.height // 192):
            scr = shot.crop((0, s * 192, 256, s * 192 + TOP)).resize((64, TOP // 4))
            for dy in range(0, 65, 4):
                d = sum(ImageStat.Stat(ImageChops.difference(
                    scr, small.crop((0, dy // 4, 64, dy // 4 + TOP // 4)))).mean) / 3
                if res is None or d < res[0]:
                    res = (d, f, s, dy)
    return res


TOP = 112


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene")
    ap.add_argument("group")
    ap.add_argument("prefix")
    ap.add_argument("--out")
    a = ap.parse_args()
    en = art(a.group, a.prefix, 1)
    d, f, s, dy = best(a.scene, en)
    print(f"{a.prefix}\t{os.path.basename(f)}\tscreen {s}\toffset {dy}\tdiff {d:.1f}")
    if a.out:
        shot = Image.open(f).convert("RGB").crop((0, s * 192, 256, s * 192 + 192))
        orig = art(a.group, a.prefix, 0).crop((0, dy, 256, dy + 192))
        pair = Image.new("RGB", (520, 192))
        pair.paste(shot, (0, 0))
        pair.paste(orig, (264, 0))
        pair.resize((1040, 384), Image.NEAREST).save(a.out)


if __name__ == "__main__":
    main()
