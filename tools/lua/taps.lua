-- Tap the touch screen at fixed frames: --var "TAPS='3460:60,100;3475:128,96'" (frame:x,y; 6-frame touch each).
-- Used to stamp the seal on the week eyecatch (room_0502_04 ends in SetEyeCatch; each tap during the eyecatch
-- places one EyeCatch/stamp seal, up to 16: 0x0208E0CC adds, 0x0208DFA0 draws).
local taps = {}
for f, x, y in string.gmatch(assert(TAPS, "TAPS not set"), "(%d+):(%d+),(%d+)") do
  taps[tonumber(f)] = "t" .. x .. "," .. y
end
L.on_frame(function(n)
  if taps[n] then L.press(taps[n], 6); L.log("TAP f" .. n .. " " .. taps[n]) end
end)
