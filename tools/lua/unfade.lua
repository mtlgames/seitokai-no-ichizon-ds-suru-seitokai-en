-- Diagnostic: clear engine A's master brightness (0x0400006C) on frames FROM..TO, to see what is drawn under a
-- full fade (the week eyecatch seal stamps animate under a black fade in room_0502_04 at ~f2018-2107).
--   --script tools/lua/unfade.lua --var FROM=2000 --var TO=2130 [--var ENG=B for engine B, 0x0400106C]
local reg = (ENG == "B") and 0x0400106C or 0x0400006C
L.on_frame(function(n)
  if n >= (FROM or 0) and n <= (TO or 1e9) then memory.writeword(reg, 0) end
end)
