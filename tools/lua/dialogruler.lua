-- Width probe for the arm9 dialog window (first-boot formatting message, the save/load error dialogs share its
-- routine: their literals sit side by side at 0x0202F2CC/D0). Writes a ruler string over the two arm9 strings at
-- 0x020B1CF8 (104 contiguous bytes: the write error + the formatting message) and points the formatting message's
-- literal at it, so the first-boot dialog draws the ruler. Run on a build with no save file:
--   emu.py build/seitokai_ruler.nds --out work/qa/ruler/dialog --script tools/lua/dialogruler.lua --frames 400 --shot-every 20
-- RULER_TEXT (optional --var) overrides the default two-line ruler; "\n" breaks a line (max 103 bytes).
local text = RULER_TEXT or ("A23456789B23456789C23456789D23456789E23456789F23456789G23456789\n" ..
                            "A23456789B23456789C23456789D2345678")
assert(#text <= 103, "ruler text over 103 bytes")
local DST, LIT = 0x020B1CF8, 0x0202F2D0
FROM = FROM or 60
L.on_frame(function(f)
  if f < FROM or f > 900 then return end   -- not before arm9 has been decompressed in place
  for i = 1, #text do memory.writebyte(DST + i - 1, text:byte(i)) end
  memory.writebyte(DST + #text, 0)
  memory.writedword(LIT, DST)
end)
