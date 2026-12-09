-- Log the game-state fields the script loader reads (docs/re/state.md), whenever one changes, frames FROM..TO.
--   emu.py ... --script tools/lua/statelog.lua [--var FROM=1200 --var TO=2000]
local G, P = 0x020C5A80, 0x020C5A80 + 0x4C28
local from, to = FROM or 0, TO or math.huge
local fields = {
  {"type", G + 0x5422, 1}, {"resume", G + 0x5150, 4}, {"reqidx", G + 0x514C, 4}, {"index", G + 0x5154, 2},
  {"room", G + 0x5424, 4}, {"theme", G + 0x5428, 1}, {"chara", G + 0x5134, 1}, {"month", P + 0x464, 1},
  {"week", P + 0x465, 1}, {"p466", P + 0x466, 1},
}
local last = ""
L.on_frame(function(f)
  if f < from or f > to then return end
  local t = {}
  for _, fd in ipairs(fields) do
    local v = fd[3] == 1 and memory.readbyte(fd[2]) or fd[3] == 2 and memory.readword(fd[2]) or memory.readdword(fd[2])
    t[#t + 1] = fd[1] .. "=" .. v
  end
  local proc = memory.readdword(0x020CAF08)
  t[#t + 1] = string.format("proc=%d obj=%08X next=%d", memory.readdword(0x020CAF04), proc,
    proc ~= 0 and memory.readdword(proc + 0x10) or -1)
  local s = table.concat(t, " ")
  if s ~= last then L.log(string.format("f%d %s", f, s)) end
  last = s
end)
