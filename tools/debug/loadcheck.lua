-- Load save slot 1 from the title and check the loaded play data (for tools/debug/save.py edits).
--   emu.py ROM --out DIR --sav EDITED.dsv --script tools/debug/warp.lua --script tools/debug/loadcheck.lua
--          --var "SCENE='load'" --var MONTH=10 --var WEEK=3 [--var "LEVEL={[1]=7}"] --frames 2600
-- Drives the load screen by touch (slot 1, then する) once warp.lua has landed on it; when the game reaches the map
-- (proc 5) or a script (proc 4) it compares P+0x464/0x465 and the levels, then logs LOAD_OK or LOAD_FAIL (exit 2).
-- A save the game rejects never shows a slot to load, so the run ends without LOAD_OK.
local P = 0x020CA6A8
local start
local done = false
L.on_frame(function(f)
  if done then return end
  local proc = memory.readdword(0x020CAF04)
  if proc == 10 and not start then
    start = f
    L.press("-", 150); L.press("t65,55", 6); L.press("-", 150); L.press("t90,100", 6); L.press("-", 60)
    L.press("a", 8)
  end
  if start and (proc == 5 or proc == 4) then
    local bad = {}
    local m, w = memory.readbyte(P + 0x464), memory.readbyte(P + 0x465)
    if MONTH and m ~= MONTH then bad[#bad + 1] = "month " .. m end
    if WEEK and w ~= WEEK then bad[#bad + 1] = "week " .. w end
    for c, lv in pairs(LEVEL or {}) do
      local v = memory.readbyte(P + 0x12C + c)
      if v ~= lv then bad[#bad + 1] = string.format("level[%d] %d", c, v) end
    end
    done = true
    if #bad == 0 then
      L.log(string.format("LOAD_OK f%d %d/%d proc=%d", f, m, w, proc))
    else
      L.log("LOAD_FAIL " .. table.concat(bad, ", "))
      L.fail("loaded save differs: " .. table.concat(bad, ", "))
    end
  end
end)
