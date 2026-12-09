-- Log NNS text drawing (arm9 0x0206DFC8 DrawText: r1=x r2=y, [sp]=string; 0x0206E0E8: r0=char code, r6=x)
-- from frame FROM on, at most MAX lines. Used for the phase-5 font spike (docs/re/fonts.md).
--   emu.py ... --debugger --script tools/debug/warp.lua --script tools/lua/drawlog.lua --var FROM=2200
local from, max, n = FROM or 0, MAX or 400, 0
local function log(s) if n < max then L.log(s); n = n + 1 end end
local function r(x) return memory.getregister("arm9." .. x) end
L.on_exec(0x0206DFC8, function()
  if L.frame < from then return end
  local sp = r("r13")
  local s = memory.readdword(sp)
  local bytes = {}
  for i = 0, 15 do bytes[#bytes + 1] = string.format("%02X", memory.readbyte(s + i)) end
  log(string.format("f%d text x=%d y=%d str=%08X %s lr=%08X", L.frame, r("r1"), r("r2"), s, table.concat(bytes, " "), r("r14")))
end)
L.on_exec(0x0206E0E8, function()
  if L.frame < from then return end
  log(string.format("f%d   char %04X x=%d", L.frame, r("r0"), r("r6")))
end)
