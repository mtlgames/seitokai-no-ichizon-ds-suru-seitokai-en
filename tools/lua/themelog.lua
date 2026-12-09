-- Probe for the theme selector (op 7B CScriptSetThemeSelect, docs/re/state.md §Theme select). Run after warp.lua:
--   emu.py ROM --out work/qa/theme --script tools/debug/warp.lua --script tools/lua/themelog.lua --var "SCENE='room_0402_05'"
-- Logs "THEME f<n> sel=<ptr> d0 d4 10c 110 154 bright" whenever any of them changes, and the PC of every write to
-- the selector's +0x10C (done) flag.
local PROC_OBJ = 0x020CAF08
local last, hooked = nil, nil
L.on_frame(function(f)
  local o = memory.readdword(PROC_OBJ)
  if o == 0 then return end
  local sel = memory.readdword(o + 0x1318)
  if sel < 0x02000000 or sel >= 0x02400000 then sel = 0 end
  local s
  if sel ~= 0 then
    s = string.format("sel=%08X d0=%d d4=%d 10c=%d 110=%d 154=%d 108=%08X bright=%04X", sel,
      memory.readdword(sel + 0xD0), memory.readdword(sel + 0xD4), memory.readdword(sel + 0x10C),
      memory.readbyte(sel + 0x110), memory.readdword(sel + 0x154), memory.readdword(sel + 0x108),
      memory.readword(0x0400106C))
    if hooked ~= sel then
      hooked = sel
      L.on_write(sel + 0x10C, sel + 0x10F, function()
        L.log(string.format("THEME_DONE_WRITE f%d pc=%08X", f, L.pc()))
      end)
    end
  else
    s = "sel=0"
  end
  if s ~= last then last = s; L.log(string.format("THEME f%d %s", f, s)) end
end)
