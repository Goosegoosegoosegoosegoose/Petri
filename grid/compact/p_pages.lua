-- p_pages.lua: what the two generator pages (EUC and Taxis) share: the layout, (compact build: comments removed; full version in the repo)
PAGES = {}
gpage = nil
gtab, glayer = { eu = 1, tax = 1, rsp = 1 }, 1
gsel = nil
gtemp = nil
local armed
local stale = true
function rgb(r, g, b, l) return (r << 24) | (g << 16) | (b << 8) | l end
GC = { eu = rgb(60, 255, 150, 5), tax = rgb(255, 90, 30, 3), temp = rgb(255, 210, 0, 4),
       roll = rgb(255, 60, 110, 9), follow = rgb(160, 90, 255, 8), piano = C.bib }
local function page() return PAGES[gpage] end
function gen_tab() return page().tabs[gtab[gpage]] end
local function layer()
  local tb = gen_tab()
  return tb[glayer] or tb[1]
end
function gen_open(p)
  if p and not PAGES[p] then return end
  gpage, glayer, gsel, armed, held, cue = p, 1, nil, nil, nil, nil
  settings, overview = false, false
  gen_state_reset()
end
function gen_pick_tab(i)
  if not page().tabs[i] then page().tool(i, true); return end
  if gtab[gpage] == i then
    glayer = glayer % #gen_tab() + 1
  else gtab[gpage], glayer = i, 1 end
  gsel, armed = nil, nil
end
local function key_value(d, x, v)
  local lo, hi, _, kind = sp_of(d)
  local n
  if kind == 1 then n = (x <= 7) and x or (x >= 11 and x <= 15 and x - 3) or nil
  elseif kind == 2 then
    local h = (hi + 1) // 2
    n = (x <= h) and x or (x > 8 and x <= 8 + hi - h and x - 8 + h) or nil
  elseif lo < 0 then n = x - 8
  elseif hi == 127 then return x * 8 - 1
  elseif lo == 0 and hi < 16 then n = x - 1
  else
    n = x
    if v > 0 and (v - x) % 16 == 0 then n = v + 16 end
    if n > hi and v > 0 then n = (lo == 0) and 0 or x end
  end
  if n and n >= lo and n <= hi then return n end
end
local function value_key(d, v)
  local lo, hi, _, kind = sp_of(d)
  if kind == 1 then return v <= 7 and v or v + 3
  elseif kind == 2 then
    local h = (hi + 1) // 2
    return v <= h and v or v - h + 8
  elseif lo < 0 then return v + 8
  elseif hi == 127 then return (v + 7) // 8
  elseif lo == 0 and hi < 16 then return v + 1 end
  return v > 0 and (v - 1) % 16 + 1 or 0
end
local function draw_fader(y, id, c)
  local P = page()
  local d = P.spec[id]
  if not d then for x = 1, 16 do led(x, y, C.off) end return end
  local lo, hi, _, kind = sp_of(d)
  local v = P.get(id)
  local k = value_key(d, v)
  local bank = (kind == 0 and hi > 16 and hi < 127) and (v - 1) // 16 or 0
  for x = 1, 16 do
    local q = C.off
    if x == k then q = (gsel == id and pulse) and C.white or c
    elseif kind > 0 then if key_value(d, x, 0) then q = dim(c, 0.12) end
    elseif lo < 0 then
      if (x >= 8 and x < k) or (x <= 8 and x > k) then q = dim(c, 0.35)
      elseif key_value(d, x, 0) then q = dim(c, 0.06) end
    elseif x < k then q = dim(c, 0.3)
    elseif bank > 0 then q = dim(c, 0.15 * bank)
    elseif key_value(d, x, 0) then q = dim(c, 0.06) end
    led(x, y, q)
  end
end
function gen_set(id, v)
  local P = page()
  local d = P.spec[id]
  if not d then return end
  gsel = id
  local lo, hi = sp_of(d)
  v = clamp(v, lo, hi)
  P.set(id, v); changed()
end
local function gen_by(id, d, faster)
  local lo, hi = sp_of(page().spec[id])
  gen_set(id, page().get(id) + (faster and faster(id, d, hi - lo) or d))
end
function gen_knob(i, d, faster)
  local id = (gtab[gpage] - 1) * 8 + i
  if page().spec[id] then gen_by(id, d, faster) end
end
function gen_updown(d, faster)
  local l = layer()
  if type(l) == "table" and l.nav then
    for _ = 1, math.abs(d) do l.nav(d > 0 and 1 or -1) end
  elseif gsel then gen_by(gsel, d, faster)
  else ps("touch a setting first, then up / down changes it") end
end
function gen_nav(x)
  if x == K_NAV_D or x == K_NAV_U then gen_updown((x == K_NAV_U) and 1 or -1)
  else page().nav((x == K_NAV_R) and 1 or -1) end
end
function gen_can(x)
  if x == K_NAV_L or x == K_NAV_R then return page().can_nav() end
  local l = layer()
  return gsel ~= nil or (type(l) == "table" and l.nav ~= nil)
end
function gen_key(x, y, z)
  local P, l = page(), layer()
  if y < 7 then
    local own = type(l) == "table"
    if own and (l.full or y > 2) then l.key(x, y, z)
    elseif y <= 2 then P.topkey(x, y, z)
    elseif z == 1 then
      local id = l + y - 3
      local d = P.spec[id]
      local v = d and key_value(d, x, P.get(id))
      if v then gen_set(id, v) end
    end
    return
  end
  local tr = tracks[cur]
  if x == 10 then
    if z == 1 then gtemp = { cur, gen_pack(cur) }
    elseif gtemp then gen_unpack(gtemp[1], gtemp[2]); gtemp = nil; changed() end
    return
  end
  if z == 0 then return end
  if x <= 8 then gen_pick_tab(x)
  elseif x == 11 then P.reroll(); changed()
  elseif x == 12 and P.print then P.print()
  elseif x == 12 and tr.eng then gen_print(cur); gen_open(nil)
  elseif x == 13 then
    if P.clear and P.clear() then changed(); return end
    if armed and get_time() - armed < 2 then
      note_off_all(cur)
      if tr.eng == gpage then tr.eng = nil end
      tr[gpage], armed = nil, nil
      changed()
    else armed = get_time(); ps("tap CLEAR again to clear this page") end
    return
  elseif x == 9 and follow_chord then
    tr.follow = not tr.follow or nil; changed()
  elseif x >= K_ENGINE then engine_key(x) end
  armed = nil
end
function set_engine(p)
  local tr = tracks[cur]
  if tr.eng == p or (p and not PAGES[p]) then return end
  note_off_all(cur)
  gen_reset(cur)
  if p == "rsp" then
    for t = 1, NT do
      if tracks[t].eng == p then note_off_all(t); tracks[t].eng = nil end
    end
  end
  tr.eng = p
  if p then ENG[p].get(cur) end
  changed()
end
local ENGINES = { [K_RSP] = "rsp", [K_ENGINE + 1] = "eu", [K_ENGINE + 2] = "tax" }
function engine_key(x)
  local p, on_set = ENGINES[x], settings
  if p and not PAGES[p] then return end
  if on_set and gpage == p and tracks[cur].eng == p then settings = false; return end
  if p and p == gpage and not on_set and PAGES[p].switch then PAGES[p].switch()
  else set_engine(p) end
  if p ~= gpage then
    gen_open(p)
    if p == "tax" then PAGES.tax.show_mode() end
    settings = on_set
  end
end
function draw_engines()
  for x = settings and K_RSP or K_ENGINE, 16 do
    local p = ENGINES[x]
    local c = p and GC[p] or GC.piano
    if p and not PAGES[p] then c = C.off elseif tracks[cur].eng ~= p then c = dim(c, 0.12) end
    led(x, 7, c)
  end
end
function gen_draw()
  local P, tb, l = page(), gen_tab(), layer()
  local own = type(l) == "table"
  if not (own and l.full) then P.top() end
  if own then l.draw() else for i = 0, 3 do draw_fader(i + 3, l + i, tb.c) end end
  local live = tracks[cur].eng == gpage and P.live and P.live()
  for i = 1, 8 do
    local t = P.tabs[i]
    local c = t and dim(t.c, i == live and 0.5 or 0.15) or not t and P.tool(i)
    if t == tb then c = (glayer > 1 and pulse) and C.white or t.c end
    led(i, 7, c)
  end
  local tr = tracks[cur]
  local eng = tr.eng
  stale = true
  led(9, 7, follow_chord and (tr.follow and GC.follow or dim(GC.follow, 0.2)) or C.off)
  led(10, 7, gtemp and C.white or dim(GC.temp, 0.5))
  led(11, 7, GC.roll)
  led(12, 7, eng and C.clip or dim(C.clip, 0.12))
  if armed and get_time() - armed > 2 then armed = nil end
  led(13, 7, armed and (pulse and C.white or C.danger) or dim(C.danger, 0.4))
  draw_engines()
end
local sure, sure_at
function pat_sure(x) return sure == x and get_time() - sure_at < 2 end
function pat_save(x)
  if pats[x] and not pat_sure(x) then
    sure, sure_at = x, get_time()
    ps("tap again to save over pattern %d", x)
  else pat_store(x); sure = nil; ps("saved pattern %d", x) end
end
local sent = {}
function gen_state_reset() sent = {}; stale = true end
function gen_state()
  if not stale then return false end
  local P, n = page(), 0
  if sent[0] ~= gtab[gpage] and not P.keep then sent = {} end
  local most = playing and 3 or 8
  local function put(i, v)
    if n < most and sent[i] ~= v then
      sent[i] = v
      midi_tx(0xAD, i, v & 127)
      n = n + 1
    end
  end
  local tr, tab = tracks[cur], gtab[gpage]
  local sel = gsel and gsel - (tab - 1) * 8 or 0
  put(0, tab); put(1, (sel > 0 and sel < 9) and sel or 0)
  put(2, tr.eng and PAGES[tr.eng].eng or 0)
  put(3, glayer); put(4, pat or 0); put(5, pat_next or 0)
  put(6, (gtemp and 1 or 0) | (tr.follow and 2 or 0)); put(7, tr.mute and 1 or 0)
  for i = 1, 8 do
    local id = (tab - 1) * 8 + i
    local d = P.spec[id]
    if d then put(15 + i, P.get(id) + ((d & 31) < 8 and 64 or 0)) end
  end
  P.state(put)
  stale = n > 0
  return stale
end
P_LOADED.pages = true
