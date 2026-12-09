-- Log copies inside MI_CpuCopy8 (arm9 0x02007E34..: r0=src r1=dst r2=size) whose src is in SRC_LO..SRC_HI, from FROM on.
-- Hooks several points of the routine, since the JIT and interpreter can miss a function entry.
--   emu.py ... --debugger --script tools/lua/copylog.lua --var SRC_LO=0x023D0000 --var SRC_HI=0x023E0000 [--var FROM=1500]
local lo, hi, from = SRC_LO or 0, SRC_HI or 0xFFFFFFFF, FROM or 0
local last = ""
for _, a in ipairs({0x02007E34, 0x02007E74, 0x02007EC8, 0x02007EF4, 0x02007F14, 0x02007F24}) do
  L.on_exec(a, function()
    if L.frame < from then return end
    local r0 = memory.getregister("arm9.r0")
    if r0 < lo or r0 > hi then return end
    local s = string.format("f%d at=%08X src=%08X dst=%08X size=%X lr=%08X", L.frame, a, r0,
      memory.getregister("arm9.r1"), memory.getregister("arm9.r2"), memory.getregister("arm9.r14"))
    if s ~= last then L.log(s) end
    last = s
  end)
end
