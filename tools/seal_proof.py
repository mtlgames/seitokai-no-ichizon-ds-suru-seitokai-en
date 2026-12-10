"""seal_proof.py: the seal part (192,0,64,64) of the trial's CharaFace*_05 textures, JP (top) vs the built ROM
(bottom), 3x, every 7th of the 42 files -> work/qa/seal_faces.png. Proof for graphics group "stamps": the game
loads face 05 at each trial clear (PackScriptNN #999 opens with SetTrialFace 5) but draws only its face parts, never
the seal part (part 2 of CharaFace*_05.dat: 5-byte rects x0,y0,x1,y1,flag; part 2 = (192,0)-(255,63)), so no
in-game frame can show it (docs/gfx_groups.md, stamps row).

    python -X utf8 tools/seal_proof.py [BUILT_ROM]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ndspy.rom  # noqa: E402
from PIL import Image  # noqa: E402

import gfx  # noqa: E402
import nitro_gfx  # noqa: E402
from gfx_stamps import FACES  # noqa: E402


def seal(rom, path):
    vals, w, h = gfx.decode(rom.getFileByName(path))[:3]
    pal = nitro_gfx.parse_rlcn(rom.getFileByName(path[:-5] + ".NCLR"))
    return gfx.preview(vals, w, h, pal).crop((192, 0, 256, 64)).resize((192, 192), Image.NEAREST)


def main():
    built = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "build/seitokai_en.nds")
    jp = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / "rom/Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"))
    en = ndspy.rom.NintendoDSRom.fromFile(built)
    picks = FACES[::7]
    sheet = Image.new("RGB", (len(picks) * 196, 392), "white")
    for i, p in enumerate(picks):
        sheet.paste(seal(jp, p), (i * 196, 0))
        sheet.paste(seal(en, p), (i * 196, 196))
    out = ROOT / "work/qa/seal_faces.png"
    sheet.save(out)
    print(out, *picks, sep="\n")


if __name__ == "__main__":
    main()
