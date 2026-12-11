-- Warp from a cold boot to a scene in tools/debug/scenes.tsv (RAM map: docs/re/state.md).
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='week_005'" --frames 900 --sheet
-- Optional: --var "SCENES=[[C:/abs/scenes.tsv]]" (default: found by walking up from OUT), --var MASH_TEXT=20
-- (press A every N frames after landing, to page through the text; with --var SHOT_TEXT=1 also shoot t<frame>.png
-- 2 frames before each press, when the line has had the longest to draw: tools/tour.py), --var SETTLE=60, --var PROOF=N (warp.png that
-- many frames after landing; default 800 for scripts, 240 for screens), --var "AFTER='300 -;8 x;120 -'" (a route
-- run once the scene has landed; don't combine with --route, whose presses would queue ahead of the warp's own), --var EXIT_AFTER=1 (end the run right after warp.png; tools/debug/warp_all.py uses it).
-- Log lines: "WARP <scene> ..." when the scene's values are applied, "WARP_LANDED f<n>" when the game consumed them
-- (script loaded / proc started), "WARP_FAIL <why>" (also exits 2 via L.fail).
-- Scene kinds (column 2 of scenes.tsv; params in column 3 as key=value, space separated):
--   title   [unlock=1]    stop at the title menu; unlock=1 sets the flags for its extra items
--   boot    at=N          no warp: just the boot, proof shot at frame N (first-boot save formatting with sav=none)
-- Script kind: props=DIGITS sets the proposal states (play +0x450..), select=N presses A every N frames until the
-- theme selector (op 7B) opens, then keys= run from there and the proof shot follows them (120 frames with no keys).
-- Any kind: keys=N:btn,N:btn.. presses after landing (proof shot 60 frames after the last); sav=NAME is read by
-- warp_all.py, which boots with work/saves/NAME.dsv (default blank.dsv; tools/debug/make_saves.py makes them).
--   script  type=week|room|theme|chara|extra idx=N [month= week= theme= chara= ca= cb=]
--                         New Game, then the first script the game loads is this one; the week card and status
--                         screen show month/week (default 4/1)
--   proc    id=N [ending=N trial=N ng=1]   from the title menu, switch to screen proc N (ids: docs/re/state.md);
--                         ng=1: New Game on 4/2 first, then switch from the map screen (in-game screens);
--                         secret=N (proc 12): bits 0/1 show the 杉崎チャプター / 碧陽美少女ファイル unlock notices
--   newgame               plain New Game (Week/000 as the game starts it)
--   date    month=M week=W [menu=N]   New Game, but the game starts on that week (its chapter script, or the map
--                         screen); menu=N then opens the X menu and picks item N (0 save .. 4 options, -1 just open)

local G = 0x020C5A80
local P = G + 0x4C28
local PROC_ID, PROC_OBJ, NONE = 0x020CAF04, 0x020CAF08, 0x80000000
local TYPES = { chara = 0, logue = 2, week = 3, room = 4, theme = 5, extra = 6 }

local function dirname(p) return p:match("^(.*)[/\\][^/\\]*$") end
local function find_scenes()
  if SCENES then return SCENES end
  local d = OUT:gsub("[/\\]+$", "")
  while d do
    local p = d .. "/tools/debug/scenes.tsv"
    local f = io.open(p, "r")
    if f then f:close(); return p end
    d = dirname(d)
  end
  error("scenes.tsv not found above " .. OUT .. "; pass --var \"SCENES=[[path]]\"")
end

local function load_scene(name)
  for line in io.lines(find_scenes()) do
    local cols = {}
    for c in (line .. "\t"):gmatch("([^\t]*)\t") do cols[#cols + 1] = c end
    if cols[1] == name then
      local s = { name = name, kind = cols[2], p = {} }
      for k, v in (cols[3] or ""):gmatch("(%w+)=([%w_%-:,]+)") do s.p[k] = tonumber(v) or v end
      return s
    end
  end
  error("unknown SCENE '" .. tostring(name) .. "' (see tools/debug/scenes.tsv)")
end

local sc = load_scene(assert(SCENE, "pass --var \"SCENE='name'\""))
local settle = SETTLE or 60
-- frames after landing for the proof shot warp.png: scripts open with fades/chapter cards up to ~800 frames long
local function keys_len(k)
  local n = 0
  for c in (k or ""):gmatch("(%d+):") do n = n + tonumber(c) end
  return n
end
local proof = sc.p.select and 1e9 or PROOF or sc.p.at or (sc.p.keys and keys_len(sc.p.keys) + 60) or ((sc.kind == "script" or sc.kind == "newgame") and 800 or sc.p.menu and 700 or 240)
local state = "boot"          -- boot -> title -> newgame -> armed -> landed
local title_at, landed_at = nil, nil

local function proc() return memory.readdword(PROC_ID) end
local function request(id)
  local o = memory.readdword(PROC_OBJ)
  if o ~= 0 then memory.writedword(o + 0x10, id) end
end
local function next_req()
  local o = memory.readdword(PROC_OBJ)
  return o ~= 0 and memory.readdword(o + 0x10) or NONE
end

local function apply_script()
  local p = sc.p
  local t = TYPES[p.type] or error("bad script type " .. tostring(p.type))
  memory.writebyte(P + 0x464, p.month or 4)
  memory.writebyte(P + 0x465, p.week or 1)
  memory.writebyte(G + 0x5422, t)
  memory.writeword(G + 0x5154, p.idx or 0)
  memory.writedword(G + 0x514C, 0)
  memory.writedword(G + 0x5150, 1)
  if p.theme then memory.writebyte(G + 0x5428, p.theme) end
  if p.chara then memory.writebyte(G + 0x5134, p.chara) end
  if t == 0 then
    -- AdvTalk init builds Chara/<chara>/<ca>_<cb>_<idx> from the chara's level (play +0x12C+chara) and G+0x513C
    -- (G+0x5138 = 0 selects that source) and stores them at [0x02179ED0] +0/+1 just before the load
    memory.writebyte(P + 0x12C + (p.chara or 0), p.ca or 1)
    memory.writedword(G + 0x5138, 0)
    memory.writebyte(G + 0x513C, p.cb or 3)
  end
  if t == 6 then memory.writeword(G + 0x5434, p.idx or 0) end
  if p.props then
    -- proposal states, a digit per proposal 0..10 (play +0x450+i: 0 closed, 1 open, 2 done). The theme selector
    -- (op 7B) lists proposal 0 if its byte is 1, any other if its byte is 1 and proposal 0's is 2, and only those
    -- proposal_data.bin allows in the current week; a list of just the last entry closes at once (docs/re/state.md)
    local s = tostring(p.props)
    for i = 1, #s do memory.writebyte(P + 0x450 + i - 1, tonumber(s:sub(i, i))) end
  end
end

L.on_frame(function(f)
  local pr = proc()
  if state == "boot" and sc.kind == "boot" then
    state = "landed"; landed_at = 0; L.log("WARP_LANDED f" .. f .. " boot")
  elseif state == "boot" then
    if sc.p.unlock then
      -- title extras: G+0x480C block +0x2FB -> 碧陽美少女ファイル, +0x2FC -> 杉崎チャプター (MainTitle 0x020A1AC0)
      memory.writebyte(G + 0x480C + 0x2FB, 1)
      memory.writebyte(G + 0x480C + 0x2FC, 1)
    end
    if pr == 2 and next_req() == NONE then request(3) end         -- skip the logos
    if pr == 3 then state, title_at = "title", f end
  elseif state == "title" then
    -- title animation: A skips to the menu; wait until the menu has settled
    if f - title_at == 40 then L.press("a", 6) end
    if f - title_at >= 40 + settle then
      if sc.kind == "title" then
        state = "landed"; landed_at = f; L.log("WARP_LANDED f" .. f .. " title")
      elseif sc.kind == "proc" and not sc.p.ng then
        if sc.p.ending then memory.writebyte(G + 0x5401, sc.p.ending) end
        if sc.p.trial then memory.writebyte(G + 0x5160, sc.p.trial); memory.writedword(G + 0x518C, 0) end
        request(sc.p.id)
        L.log(string.format("WARP %s proc=%d f%d", sc.name, sc.p.id, f))
        state = "armed"
      else
        state = "newgame"
      end
    end
  elseif state == "newgame" then
    if memory.readbyte(P + 0x464) ~= 0 then                         -- New Game has initialised the play data
      if sc.kind == "script" then
        apply_script()
        L.log(string.format("WARP %s type=%s idx=%d month=%d week=%d f%d", sc.name, sc.p.type, sc.p.idx or 0,
          sc.p.month or 4, sc.p.week or 1, f))
      elseif sc.kind == "date" or sc.kind == "proc" then                -- proc: an in-game screen, from the map
        memory.writebyte(P + 0x464, sc.p.month or 4)
        memory.writebyte(P + 0x465, sc.p.week or 2)
        L.log(string.format("WARP %s month=%d week=%d f%d", sc.name, sc.p.month or 4, sc.p.week or 2, f))
      end
      state = "armed"
    elseif f % 20 == 0 then
      -- はじめから: title menu cursor at MainTitle +0x17E0 (0 はじめから; with a save the default is 1 つづきから)
      if pr == 3 then memory.writebyte(memory.readdword(PROC_OBJ) + 0x17E0, 0) end
      L.press("a", 6)
    end
  elseif state == "armed" then
    if sc.kind == "proc" and sc.p.ng and not sc.requested then
      -- in-game screen: wait for the map (New Game on 4/2), let it settle, then switch
      if pr == 5 then
        sc.loaded_at = sc.loaded_at or f
        if f - sc.loaded_at == 120 then
          request(sc.p.id); sc.requested = true
          L.log(string.format("WARP %s proc=%d (in game) f%d", sc.name, sc.p.id, f))
        end
      end
    elseif sc.kind == "proc" then
      if pr == sc.p.id then
        state = "landed"; landed_at = f; L.log("WARP_LANDED f" .. f .. " proc=" .. pr)
        if sc.p.secret then   -- proc 12 state 6 = queue the notices (docs/re/state.md); else it goes on to the week card
          memory.writedword(0x020CAF0C, sc.p.secret % 2)
          memory.writedword(0x020CAF10, math.floor(sc.p.secret / 2) % 2)
          memory.writebyte(memory.readdword(PROC_OBJ) + 0x680F, 6)
        end
      end
    elseif sc.kind == "date" and pr == 5 then
      state = "landed"; landed_at = f; L.log("WARP_LANDED f" .. f .. " map")
    else
      if memory.readdword(G + 0x5150) == 0 and pr == 4 then
        state = "landed"; landed_at = f; L.log("WARP_LANDED f" .. f .. " script")
      elseif sc.kind == "script" and pr ~= 4 and memory.readdword(G + 0x5150) ~= 0 then
        -- WeekStart may rewrite them; keep ours. Not once the flag is 0: AdvTalk has loaded the script while the proc
        -- id still names the old proc for a frame, and re-applying set the flag again, so the scene played but never
        -- "landed" (room_0502_00, chara_19_01_3_000 under --debugger with the blank save)
        apply_script()
        -- a week with no WeekStart entry goes to the map (proc 5); send it to AdvTalk, which loads ours
        if next_req() == 5 then request(4) end
      end
    end
  elseif state == "landed" then
    if f == landed_at + 1 and (AFTER or sc.p.menu or (sc.p.keys and not sc.p.select)) then
      -- keys=120:-,8:a,200:- in scenes.tsv is the same as AFTER='120 -;8 a;200 -'
      local seq = AFTER or (sc.p.keys and sc.p.keys:gsub(":", " "):gsub(",", ";"))
      if sc.p.menu then
        -- X opens the in-game menu: 0 セーブ, 1 ロード, 2 ハーレムビジョン, 3 二つ名, 4 オプション; menu=-1 only opens it
        seq = "200 -;8 x;90 -"
        for _ = 1, math.max(sc.p.menu, 0) do seq = seq .. ";8 down;40 -" end
        if sc.p.menu >= 0 then seq = seq .. ";8 a;30 -" end
      end
      for step in seq:gmatch("[^;]+") do
        local n, spec = step:match("^%s*(%d+)%s+(%S+)%s*$")
        L.press(assert(spec, "bad AFTER step: " .. step), tonumber(n))
      end
    end
    if f - landed_at == 2 and sc.kind ~= "proc" and sc.kind ~= "title" then
      -- the loaded script's header id (u32 at file start, kept at script object +0xB6C; AdvTalk proc +0x24C)
      local id = memory.readdword(memory.readdword(PROC_OBJ) + 0x24C + 0xB6C)
      L.log(string.format("WARP_SCRIPT_ID 0x%X", id))
      if sc.p.id and tonumber(sc.p.id) ~= id then
        L.log(string.format("WARP_FAIL script id 0x%X, expected 0x%X", id, sc.p.id))
        L.fail(string.format("%s: loaded script id 0x%X, expected 0x%X", sc.name, id, sc.p.id))
      end
    end
    if sc.p.select then
      -- page through the script with A every <select> frames until the theme selector (op 7B) opens: its object
      -- sits at AdvTalk +0x1318 while it is up; then stop pressing, shoot it and run keys= from there
      if not sc.sel_at then
        if memory.readdword(memory.readdword(PROC_OBJ) + 0x1318) ~= 0 then
          sc.sel_at = f; L.log("WARP_THEME_SELECT f" .. f)
          proof = f - landed_at + (sc.p.keys and keys_len(sc.p.keys) + 60 or 120)
          if sc.p.keys then
            for step in sc.p.keys:gmatch("[^,]+") do
              local n, b = step:match("^(%d+):(%S+)$")
              L.press(b, tonumber(n))
            end
          end
        elseif f - landed_at > 4000 then
          L.fail(sc.name .. ": no theme selector within 4000 frames")
        elseif (f - landed_at) % sc.p.select == 0 then
          L.press("a", 6)
        end
      else
        -- warped in, the selector's screen stays at full black brightness (the game's fade-in from the map is
        -- skipped): hold both master brightness registers at 0 while it is up
        memory.writeword(0x0400006C, 0)
        memory.writeword(0x0400106C, 0)
      end
    end
    if MASH_TEXT then
      -- next press MASH_TEXT frames after the last; with tools/lua/textlog.lua loaded, also not before the current
      -- message has had time to type out (about 2 frames per byte, measured 2026-12-10): an A press while a line
      -- types skips it unseen
      local due = (WARP_LAST_PRESS or landed_at) + MASH_TEXT
      if TL_MSG_AT then due = math.max(due, TL_MSG_AT + 30 + math.floor(2.2 * TL_MSG_LEN)) end
      if SHOT_TEXT and f == due - 2 then L.shot(string.format("t%06d.png", f)) end
      if f >= due then
        -- CHOICE_PICK=k (with textlog.lua): at a choice that came up since the last press, move the cursor down k
        -- times (wrapping at the option count) before A, so a run takes option k's branch
        -- CHOICE_PICK='20' (a string of digits): the i-th choice takes digit i, cycling (Week/016: option 2 at
        -- the first Choice, then 0 at the second; a constant 2 loops back to the first)
        if CHOICE_PICK and TL_CHOICE_AT and TL_CHOICE_AT > (WARP_LAST_PRESS or 0) then
          local cp = CHOICE_PICK
          if type(cp) == "string" then
            WARP_NCHOICE = (WARP_NCHOICE or 0) + 1
            local i = (WARP_NCHOICE - 1) % #cp + 1
            cp = tonumber(cp:sub(i, i))
          end
          local k = cp % math.max(TL_CHOICE_N or 1, 1)
          for _ = 1, k do L.press("down", 6); L.press("-", 6) end
          L.log(string.format("CHOICE_PICK %d of %d f%d", k, TL_CHOICE_N or 0, f))
          WARP_LAST_PRESS = f + 12 * k
        else
          WARP_LAST_PRESS = f
        end
        L.press("a", 6)
      end
    end
    if f - landed_at == proof then L.shot("warp.png"); L.log("WARP_SHOT f" .. f) end
    if EXIT_AFTER and f - landed_at >= proof then L.log("final frame " .. f); L.finish(0) end
  end
end)
