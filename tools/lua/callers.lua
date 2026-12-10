-- Log the calls of the arm9 function at FN from frame FROM on (at most MAX, default 12): lr, r0..r3 and the first
-- three stack words (stack arguments at entry). Walk a value up the call chain by re-running with FN = the function
-- holding the last lr (how the book-list centring at 0x0209ACD8 was found, docs/re/fonts.md).
--   emu.py ROM --out work/qa/x --debugger --script tools/debug/warp.lua --script tools/lua/callers.lua
--       --var "SCENE='book_voice'" --var FN=0x0206DEA4 --var FROM=921 --frames 922
local n, from, max = 0, FROM or 0, MAX or 12
L.on_exec(assert(FN), function()
  if L.frame < from or n >= max then return end
  n = n + 1
  local function r(x) return memory.getregister("arm9." .. x) end
  local sp = r("r13")
  L.log(string.format("f%d CALL lr=%08X r0=%08X r1=%08X r2=%08X r3=%08X sp=%08X %08X %08X", L.frame, r("r14"),
    r("r0"), r("r1"), r("r2"), r("r3"), memory.readdword(sp), memory.readdword(sp + 4), memory.readdword(sp + 8)))
end)
