-- Stress probe "full list": unlock every epithet. The Epithets list (X menu > Epithets) reads one unlock byte per
-- epithet at G+0x508F..G+0x50A2 (0x020CAB0F-0x020CAB22, read by 0x020222B0; G+0x508E 0x020CAB0E is read just
-- before by 0x0202227C, guess: the chosen one). Found with tools/lua/readrange.lua over G while the list opened.
--   emu.py ... --script tools/debug/warp.lua --script tools/lua/epithets_all.lua [--var EPI_VAL=1]
local v = EPI_VAL or 1
L.on_frame(function()
  for i = 0, 19 do memory.writebyte(0x020CAB0F + i, v) end
end)
