-- Text coverage hook (references/emulator-qa.md §Text coverage): log "TEXT <hex key>" once per distinct script string
-- the game runs, key = tools/strings.py key() of the string's bytes (the game's own parsed copy, NUL-ended).
--   Msg / MsgEx execute 0x0207DAB0 (r0 = command: +0x20 name ptr when +0x18 != 0, +0x24 text ptr; docs/re/script.md)
--   Choice execute 0x0207668C (r0 = command: +0x14 u8 n, +0x20 array of n option text ptrs)
--   emu.py ... --script tools/debug/warp.lua --script tools/lua/textlog.lua
local seen = {}
local MOD = 2147483647

local function key(a)
  if a < 0x02000000 or a >= 0x02400000 then return nil end
  local h = 0
  for i = 0, 1023 do
    local b = memory.readbyte(a + i)
    if b == 0 then break end
    h = (h * 31 + b) % MOD
  end
  return h
end

local function log(a)
  local h = key(a)
  if h and not seen[h] then
    seen[h] = true
    L.log(string.format("TEXT %X", h))
  end
end

-- TL_MSG_AT / TL_MSG_LEN (globals): frame the current message started and its byte length; tools/debug/warp.lua
-- MASH_TEXT waits for it to type out before pressing A
local last_ptr, last_key
L.on_exec(0x0207DAB0, function()
  local o = memory.getregister("arm9.r0")
  if memory.readdword(o + 0x18) ~= 0 then log(memory.readdword(o + 0x20)) end
  local p = memory.readdword(o + 0x24)
  log(p)
  if p ~= last_ptr then
    last_ptr, last_key = p, key(p)
    TL_MSG_AT, TL_MSG_LEN = L.frame, memory.readbyte(o + 0x28)
  end
end)

-- "ROT <key>": the current message is laid out in rotated (hold-the-DS-sideways) mode. Layout step 0x02072820
-- (tools/vwf.py hook site): sl = Msg object, +0x6A4 != 0 when rotated (docs/re/fonts.md). Sideways lines run down
-- the bottom screen and need their own width budget (group "sideways_msg" in docs/boxes.tsv)
local rot_seen = {}
L.on_exec(0x02072820, function()
  if not last_key or rot_seen[last_key] then return end
  local m = memory.getregister("arm9.r10")
  if m >= 0x02000000 and m < 0x02400000 and memory.readdword(m + 0x6A4) ~= 0 then
    rot_seen[last_key] = true
    L.log(string.format("ROT %X", last_key))
  end
end)

L.on_exec(0x0207668C, function()
  local o = memory.getregister("arm9.r0")
  -- +0x18/+0x1C are other per-option arrays (option objects; logging those hashed 0x020B.. vtables, so no option
  -- ever matched strings.tsv); +0x20 is the array of option text pointers (checked in game, Chara/00/01_3_000)
  local n, arr = memory.readbyte(o + 0x14), memory.readdword(o + 0x20)
  if arr < 0x02000000 or arr >= 0x02400000 then return end
  for k = 0, n - 1 do log(memory.readdword(arr + 4 * k)) end
  if TL_CHOICE_ARR ~= arr then   -- TL_CHOICE_AT / TL_CHOICE_N: warp.lua CHOICE_PICK
    TL_CHOICE_ARR, TL_CHOICE_AT, TL_CHOICE_N = arr, L.frame, n
  end
end)
