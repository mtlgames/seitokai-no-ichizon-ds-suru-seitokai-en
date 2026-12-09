-- Log, per PC, the lowest and highest address it reads in WATCH_LO..WATCH_HI and how often (dumped every 60 frames
-- and at the end). Use with emu.py --debugger (JIT misses read hooks).
--   emu.py ... --debugger --script tools/lua/readrange.lua --var WATCH_LO=0x023da8cc --var WATCH_HI=0x023dfcc0 [--var FROM=1500]
local lo, hi, from = assert(WATCH_LO), assert(WATCH_HI), FROM or 0
local seen, order = {}, {}
L.on_read(lo, hi, function(addr, size)
  if L.frame < from then return end
  local pc = L.pc()
  local s = seen[pc]
  if not s then
    s = {lo = addr, hi = addr, n = 0, size = size, f = L.frame}
    seen[pc] = s
    order[#order + 1] = pc
  end
  if addr < s.lo then s.lo = addr end
  if addr > s.hi then s.hi = addr end
  s.n = s.n + 1
end)
L.on_frame(function(f)
  if f % 60 == 0 and #order > 0 then
    L.log("-- frame " .. f)
    for _, pc in ipairs(order) do
      local s = seen[pc]
      L.log(string.format("pc=%08X first=f%d lo=%08X hi=%08X n=%d size=%s", pc, s.f, s.lo, s.hi, s.n, tostring(s.size)))
    end
  end
end)
