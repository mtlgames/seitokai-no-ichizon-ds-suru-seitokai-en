# ROM layout

- Game: 生徒会の一存 ～DSする生徒会～ (Kadokawa Shoten / Fujimi Shobo, 2010; developed by Seventh Code / Info Spicy).
  Header title `STUDENT1ZON`, game code `B7XJ`. Dump: 134,217,728 bytes, SHA-1 in `rom.sha1`.
- **Prior work (2026-12-09 web search):** no English or other fan translation found. One ROM listing named
  "(Patched)" is most likely an anti-piracy fix, not a translation.
- arm9: 473,468 bytes stored, BLZ-compressed (796,056 decompressed via ndspy `loadArm9()`), RAM 0x02000000.
  arm7 156,528. One arm9 overlay (overlay 0, RAM 0x02179F00, 0x1EA0 bytes, compressed).
- NitroFS: 4,463 files under `_Data/`. No compression on the text files (the `lz10/lz11` hits in `nds_ls.py` output are
  script files whose first byte happens to be 0x10/0x11: their script id). Graphics are plain Nitro RGCN/RLCN/RCSN/RECN
  files (no LZ). Audio: `Sound/Voice` (1,429), `Bgm` (21 files, 56 MB), `Se`.
- **Free space (verified):** last file ends at ROM 0x06CCD040; 19.2 MiB of 0xFF follow up to the 128 MiB cartridge
  end. ndspy can grow any file.
- ndspy `save()` gotchas (platform-nds.md): restore `orig[0x1000:0x1004]` (here `00 00 00 00`) and pad to
  0x08000000 with 0xFF for the identity build. **Verified** by `tests/test_build.py` (`tools/build.py --identity`
  prints "identical"; also with every file written back).
- No nested archives (no NARC/PAK): files are plain Nitro graphics, script `.dat`, sound. The only compressed parts
  are arm9 and overlay 0. Overlay 0 recompresses byte-exact; arm9 does **not** (ndspy BLZ gives the same length,
  different bytes) but decompresses back to the same code (tested), so a build that patches arm9 can recompress it.
- Banner at ROM 0xBB200: all six language title slots hold the Japanese kana title (text-locations.md).
