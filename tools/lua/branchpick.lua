-- Branch forcing for text coverage (phase 8, references/emulator-qa.md §Text coverage): make the script interpreter
-- take branches a tour never reaches by itself.
--   RAND_PICK=k   RandJump (op 31) execute 0x02079510 takes rand(n) from 0x02037CF4; at 0x02079520 (`and r2, r0,
--                 #0xff`, r4 = command: +0x14 u8 n) r0 is replaced by k % n. Global RAND_PICK may be changed by
--                 other probes between commands (tools/lua/trialcover.lua does).
--   IF_FORCE=0|1  If (op 02) execute 0x02077CDC: the condition tree's result returns in r0 at 0x02077CF4 (stored to
--                 +0x24; slot 5 0x02077D34 then picks +0x1C when set, else +0x20); replaced by IF_FORCE.
--   EYE_PICK=k    SetEyeContact (op B8: the player looks at one of up to 4 characters; u8 u8 n; n x {slot, label, ?})
--                 next-target getter 0x02081EF0 (r0 = command): +0x2C u8 = the pick (0xFF while none), +0x34 + 4i =
--                 the resolved target of valid entry i (0 = unused). The interpreter calls it once, when the
--                 default branch ends (seen: lr 0x0207C6F4, pick still 0xFF with no touch); the pick is set to
--                 (k + uses so far) % (valid entries), so a run that loops back through "look around more" (Choice
--                 option 1 in the rooms) visits every character.
-- Log lines: "RAND <k> of <n> f<frame>", "IF <forced> was <r0> f<frame>", "EYE <k> of <n> was <pick>" (200 each).
local nr, ni, ne = 0, 0, 0
L.on_exec(0x02081EF0, function()
  if EYE_PICK == nil then return end
  local o = memory.getregister("arm9.r0")
  local was = memory.readbyte(o + 0x2C)
  local n = 0
  while n < 4 and memory.readdword(o + 0x34 + 4 * n) ~= 0 do n = n + 1 end
  if n == 0 then return end
  local k = (EYE_PICK + ne) % n
  memory.writebyte(o + 0x2C, k)
  ne = ne + 1
  if ne <= 200 then L.log(string.format("EYE %d of %d was %d f%d", k, n, was, L.frame)) end
end)
L.on_exec(0x02079520, function()
  if RAND_PICK == nil then return end
  local n = memory.readbyte(memory.getregister("arm9.r4") + 0x14)
  if n == 0 then return end
  local k = RAND_PICK % n
  memory.setregister("arm9.r0", k)
  nr = nr + 1
  if nr <= 200 then L.log(string.format("RAND %d of %d f%d", k, n, L.frame)) end
end)
L.on_exec(0x02077CF4, function()
  if IF_FORCE == nil then return end
  local was = memory.getregister("arm9.r0")
  memory.setregister("arm9.r0", IF_FORCE)
  ni = ni + 1
  if ni <= 200 then L.log(string.format("IF %d was %d f%d", IF_FORCE, was, L.frame)) end
end)
