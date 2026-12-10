-- Clear a trial (mini-game) through its own clear path: at the score check 0x020378A4 (cmp r7=score,
-- r1=threshold from trial+0x12B2; >= runs the clear unit trial+0x12B6, i.e. PackScriptNN #999, mode 1), set the
-- threshold to 0 so the next scored touch clears. Used to see the CharaFace*_05 "Approved" seal faces.
--   --script tools/debug/warp.lua --script tools/lua/trialclear.lua --var "SCENE='trial_00'" --var "AFTER='600 -;6 t128,80;...'"
local fired = false
L.on_exec(0x02037894, function()   -- r2 = trial+0x12AE (nonzero skips the clear check)
  L.log(string.format("CHECK f%d score=%d flag=%d", L.frame, memory.getregister("arm9.r7"), memory.getregister("arm9.r2")))
  if not fired then memory.setregister("arm9.r2", 0) end
end)
L.on_exec(0x020378A4, function()
  if fired then return end
  fired = true
  L.log(string.format("CLEAR f%d score=%d threshold=%d", L.frame, memory.getregister("arm9.r7"),
    memory.getregister("arm9.r1")))
  memory.setregister("arm9.r1", 0)
end)
