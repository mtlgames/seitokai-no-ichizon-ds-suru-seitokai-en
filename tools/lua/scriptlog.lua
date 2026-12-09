-- Log every script file the game loads (frame, path) from the script loader 0x0207B54C, right after its path builder
-- 0x0208E320 returns (hooked at 0x0207B584: r4 = the path buffer on the stack). With DUMP=1 also dump main RAM at each
-- load (ram_load<N>_f<frame>.bin) for diffing the game-state struct at 0x020C5A80.
--   emu.py ... --script tools/lua/scriptlog.lua [--var DUMP=1]
local n = 0
local function cstr(a, max)
  local t = {}
  for i = 0, (max or 96) - 1 do
    local b = memory.readbyte(a + i)
    if b == 0 then break end
    t[#t + 1] = string.char(b)
  end
  return table.concat(t)
end
L.on_exec(0x0207B584, function()
  n = n + 1
  local path = cstr(memory.getregister("arm9.r4"))
  L.log(string.format("SCRIPT f%d n%d %s", L.frame, n, path))
  if DUMP then L.dump_ram(string.format("ram_load%02d_f%06d.bin", n, L.frame)) end
end)
