-- epithet.lua: stress probe for the save-slot card. --var EPI=n draws epithet n (0-19, the arm9 table at
-- 0x020BE808) on every slot card in place of the saved one: the card reads the index with ldrsb r1 at 0x02092030
-- and loads the pointer at 0x02092038 (tools/vwf.py, docs/re/state.md). Use with warp.lua SCENE='load_slot'.
L.on_exec(0x02092038, function()
  memory.setregister("arm9.r1", EPI or 0)
end)
