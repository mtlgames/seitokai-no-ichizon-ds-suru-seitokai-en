-- Branch forcing for text coverage (phase 8, references/emulator-qa.md §Text coverage): make the script interpreter
-- take branches a tour never reaches by itself.
--   RAND_PICK=k   RandJump (op 31) execute 0x02079510 takes rand(n) from 0x02037CF4; at 0x02079520 (`and r2, r0,
--                 #0xff`, r4 = command: +0x14 u8 n) r0 is replaced by k % n. Global RAND_PICK may be changed by
--                 other probes between commands (tools/lua/trialcover.lua does).
--   IF_FORCE=0|1  If (op 02) execute 0x02077CDC: the condition tree's result returns in r0 at 0x02077CF4 (stored to
--                 +0x24; slot 5 0x02077D34 then picks +0x1C when set, else +0x20); replaced by IF_FORCE, or
--                 with IF_FORCE='001' (string) by its digits in turn, cycling.
--   EYE_PICK=k    SetEyeContact (op B8: the player looks at one of up to 4 characters; u8 u8 n; n x {slot, label, ?})
--                 next-target getter 0x02081EF0 (r0 = command): +0x2C u8 = the pick (0xFF while none), +0x34 + 4i =
--                 the resolved target of valid entry i (0 = unused). The interpreter calls it once, when the
--                 default branch ends (seen: lr 0x0207C6F4, pick still 0xFF with no touch); the pick is set to
--                 (k + uses so far) % (valid entries), so a run that loops back through "look around more" (Choice
--                 option 1 in the rooms) visits every character. EYE_PICK<0 leaves it alone: Room/0404_00's entries
--                 all end the scene, only the untouched pick runs on to the proposal If.
--   SWITCH_PICK=k Switch (op 73: u8 source, u16 var, n; n x {u8 kind, s16 value, u8 label}) execute 0x0207F834:
--                 0x0207F844 gets the value into r0; the loop takes the first entry (6 bytes each at [cmd+0x1C],
--                 n at cmd+0x18) with kind 0 and value == r0, or kind 1 (default). At 0x0207F848 r0 is replaced by
--                 the value of entry (k + uses so far) % n, or by -32768 (no entry: the default or fall-through)
--                 when that entry is a default (SWITCH_FIXED=true: entry k % n, no rotation). Rooms use it after a proposal (source 0x28), trial packs' #890 on
--                 var 0x14, Chara/*/01_3_000 (source 0x2D), the week dispatchers (vars 0x37/0x38/0x68).
-- Log lines: "RAND <k> of <n> f<frame>", "IF <forced> was <r0> f<frame>", "EYE <k> of <n> was <pick>",
-- "SWITCH <k> of <n> was <r0> f<frame>" (200 each).
local nr, ni, ne, ns = 0, 0, 0, 0
L.on_exec(0x0207F848, function()
  if SWITCH_PICK == nil then return end
  local o = memory.getregister("arm9.r5")
  local n = memory.readbyte(o + 0x18)
  if n == 0 then return end
  local k = (SWITCH_PICK + (SWITCH_FIXED and 0 or ns)) % n
  local e = memory.readdword(o + 0x1C) + 6 * k
  local was = memory.getregister("arm9.r0")
  local v = 0xFFFF8000   -- -32768 as the 32-bit register value
  if memory.readbyte(e) == 0 then
    v = memory.readword(e + 2)
    if v >= 0x8000 then v = v + 0xFFFF0000 end   -- ldrsh: sign-extended
  end
  memory.setregister("arm9.r0", v)
  ns = ns + 1
  if ns <= 200 then L.log(string.format("SWITCH %d of %d was %d f%d", k, n, was, L.frame)) end
end)
L.on_exec(0x02081EF0, function()
  if EYE_PICK == nil then return end
  local o = memory.getregister("arm9.r0")
  local was = memory.readbyte(o + 0x2C)
  local n = 0
  while n < 4 and memory.readdword(o + 0x34 + 4 * n) ~= 0 do n = n + 1 end
  if n == 0 then return end
  if EYE_PICK < 0 then   -- leave the pick alone (0xFF: no eye contact; the default branch's own flow goes on)
    ne = ne + 1
    if ne <= 200 then L.log(string.format("EYE none of %d was %d f%d", n, was, L.frame)) end
    return
  end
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
  -- IF_FORCE='001' (a string of 0/1): the i-th If executed gets digit i, cycling. Reaches a label behind a
  -- chain of Ifs (Theme/000/000 label 05: If 70, 72 false then If 74 true), which all-0 / all-1 never do.
  local v = IF_FORCE
  if type(v) == "string" then v = tonumber(v:sub(ni % #v + 1, ni % #v + 1)) end
  memory.setregister("arm9.r0", v)
  ni = ni + 1
  if ni <= 200 then L.log(string.format("IF %d was %d f%d", v, was, L.frame)) end
end)
