-- Log reads through the memory-stream Read (arm9 0x02049D3C; hooked at 0x02049D54, after its push {r3,r4,r5,lr}:
-- r5=stream (+0x60 buf, +0x64 pos), r4=size, caller lr at [sp+12]) on frames FROM..TO: position, size, caller, bytes.
-- Finds the script parser and its field layout. (A hook on the function entry never fired: JIT/interpreter miss.)
--   emu.py ... --debugger --script tools/lua/streamlog.lua --var FROM=1562 --var TO=1562 [--var MAXLINES=4000]
local from, to, maxl = FROM or 0, TO or math.huge, MAXLINES or 4000
local n = 0
L.on_exec(0x02049D54, function()
  if L.frame < from or L.frame > to or n >= maxl then return end
  local s = memory.getregister("arm9.r5")
  local size = memory.getregister("arm9.r4")
  local sp = memory.getregister("arm9.r13")
  local buf = memory.readdword(s + 0x60)
  local pos = memory.readdword(s + 0x64)
  local t = {}
  for i = 0, math.min(size, 16) - 1 do t[#t + 1] = string.format("%02X", memory.readbyte(buf + pos + i)) end
  L.log(string.format("f%d buf=%08X pos=%05X size=%d lr=%08X %s", L.frame, buf, pos, size, memory.readdword(sp + 12),
    table.concat(t, " ")))
  n = n + 1
end)
