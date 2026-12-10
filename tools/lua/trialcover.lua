-- Trial text coverage: each time the trial (mini-game) runs a unit of its PackScriptNN (0x02036E60(trial, idx, mode):
-- remaps idx, then looks it up in the pack's {size, index} table at trial+0xDBC and loads it via 0x0207B5BC), replace
-- the index at 0x02036EBC (r6, after the remap) with the next entry of a queue, so a run of touches plays every unit
-- with every RandJump and Switch branch. Use with tools/lua/branchpick.lua (RAND_PICK and SWITCH_PICK are set here
-- per queue entry).
--   UNITS="idx:n,idx:n,.."  each unit and its widest RandJump or Switch (n = 1: none); the queue is every (idx, k < n).
--   tools/trialcover.py builds the list from the pack and drives the touches.
-- Log: "UNIT <idx> <k> f<frame>" per forced load, "UNITS_DONE f<frame>" when the queue runs out.
local q = {}
for idx, n in (assert(UNITS, "pass --var UNITS")):gmatch("(%d+):(%d+)") do
  for k = 0, tonumber(n) - 1 do q[#q + 1] = { tonumber(idx), k } end
end
local pos, done_at = 0, nil
L.on_exec(0x02036EBC, function()
  if pos >= #q or L.frame < (TOUCH_FROM or 1500) then return end   -- the trial's own opening unit runs as is
  pos = pos + 1
  local e = q[pos]
  memory.setregister("arm9.r6", e[1])
  RAND_PICK = e[2]
  SWITCH_PICK, SWITCH_FIXED = e[2], true
  L.log(string.format("UNIT %d %d f%d", e[1], e[2], L.frame))
  if pos == #q then done_at = L.frame; L.log(string.format("UNITS_DONE f%d", L.frame)) end
end)

-- Touches: TOUCH_EVERY frames (default 330) from frame TOUCH_FROM (default 1500), cycling over a few points of the
-- heroine; each touch makes the trial load a unit (the queue's next). A presses come from warp.lua MASH_TEXT.
-- The run ends TAIL frames (default 900) after the last queued unit.
local every, from, tail = TOUCH_EVERY or 330, TOUCH_FROM or 1500, TAIL or 900
local nt = 0
L.on_frame(function()
  local f = L.frame
  if done_at then
    if f - done_at >= tail then L.log("final frame " .. f); L.finish(0) end
    return
  end
  if f >= from and (f - from) % every == 0 then
    L.press(string.format("t%d,%d", 100 + (nt % 5) * 15, 50 + (nt % 3) * 15), 6)
    nt = nt + 1
  end
end)
