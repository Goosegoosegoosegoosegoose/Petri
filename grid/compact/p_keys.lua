-- p_keys.lua: Petri's keys and MIDI input: what every key press does. (compact build: comments removed; full version in the repo)
function info()
  local kind = KIT_TRACKS[cur] and "kit" or (NOTE_NAMES[ROOT + 1] .. " " .. SCALES[SCALE].name)
  ps("%d bpm, track %d: %s (%d steps)", BPM, cur, kind, tracks[cur].len)
end
function select_track(t)
  if held and held.preview then midi_note_off(held.preview, 0, cur) end
  tracks[cur].view = view_deg
  cur = t; held = nil; cue = nil
  view_deg = tracks[cur].view
  clamp_view()
  local e = tracks[t].eng
  if e and PAGES and PAGES[e] and gpage ~= e then gen_open(e) end
  if e == "tax" and gpage == e then PAGES.tax.show_mode() end
  gsel = nil
end
function page_of(x)
  if x == K_EUC then return "eu"
  elseif x == K_TAX then return PAGES and PAGES.rsp and not PAGES.tax and "rsp" or "tax" end
end
local function toolbar(x)
  local page = COLS * zoom()
  if x <= NT then
    if x == cur and not settings then
      overview = true; held = nil
      ps("overview: tap a key to jump there")
    else
      select_track(x)
      info()
    end
  elseif x >= K_BIB and x <= K_TAX then
    local p = page_of(x)
    clear_armed = nil
    page_held = { x = x, t = get_time(), here = gpage == p and not overview }
    if gpage ~= p and gen_open then gen_open(p) end
  elseif gpage and not settings and x >= K_NAV_L and x <= K_NAV_U then
    gen_nav(x)
  elseif x == K_NAV_L or x == K_NAV_R then
    if not held then
      view_step = view_step + ((x == K_NAV_R) and 1 or -1) * page
      clamp_view()
      show_cue("bar")
    end
  elseif x == K_NAV_D or x == K_NAV_U then
    local dir = (x == K_NAV_U) and 1 or -1
    if held then
      local l, v = get_note(cur, held.step, held.deg)
      if l then
        v = math.max(1, math.min(127, v + dir * 12))
        set_note(cur, held.step, held.deg, l, v)
        held.edited = true
        ps("velocity %d", v)
      end
    else
      view_deg = view_deg + dir
      clamp_view()
      show_cue("oct")
    end
  elseif x == K_PLAY then
    if playing then stop() else start(false) end
  end
end
local function settings_key(x, y)
  cue = nil
  if y == 1 and x <= #SCALES then
    SCALE = x; changed(); clamp_view(); info()
  elseif y == 2 or y == 3 then
    local pc = root_at(x, y)
    if pc then ROOT = pc; changed(); clamp_view(); info() end
  elseif y == 4 then
    if x <= #ZOOMS then
      zoom_i = x; clamp_view()
    elseif x >= 6 and x <= 13 then
      push_undo(cur)
      tracks[cur].len = LENGTHS[x - 5]; changed(); clamp_view(); info()
    end
  elseif y == 5 then
    if x == K_OCT_D or x == K_OCT_U then
      view_deg = view_deg + ((x == K_OCT_U) and 1 or -1) * #SCALES[SCALE].s
      clamp_view()
    elseif TEMPO_KEYS[x] and not external then
      set_bpm(BPM + TEMPO_KEYS[x])
    elseif x == K_TAP and not external then
      tap()
    end
  elseif y == 6 then
    if x == K_COPY then copy_clip()
    elseif x == K_PASTE then paste_clip()
    elseif x == K_DOUBLE then double_clip()
    elseif x == K_BCOPY then copy_bar()
    elseif x == K_BPASTE then paste_bar()
    elseif x == K_UNDO then undo()
    elseif x == K_REDO then redo()
    elseif x == K_CLEAR then
      if clear_armed then
        clear_clip(); clear_armed = nil
      else
        clear_armed = get_time()
        ps("tap CLEAR again to clear track %d", cur)
      end
    end
  elseif y == 7 and x >= K_RSP and engine_key then engine_key(x)
  elseif y == 7 and x <= NT then
    tracks[x].mute = not tracks[x].mute
    if tracks[x].mute then note_off_all(x) end
    changed()
  end
  if not (y == 6 and x == K_CLEAR) then clear_armed = nil end
end
local function overview_key(x, y)
  overview = false
  select_track(ov_row(y))
  view_step = (x - 1) * OV_STEPS
  clamp_view()
  show_cue("bar")
  info()
end
function page_hold()
  local h = page_held
  if not h or h.done or get_time() - h.t < HOLD_ACTIVE then return end
  h.done = true
  local p = page_of(h.x)
  if p and not PAGES[p] then return end
  set_engine(p)
  if gpage ~= p then gen_open(p) end
  settings = false
  ps("track %d plays %s", cur, p == "eu" and "Euclid" or p == "tax" and "Taxis" or p == "rsp" and "Response" or "Biblion")
  changed()
end
event_grid = function(x, y, z)
  if z == 0 and resp_up and resp_up(x, y) then draw(); return end
  if overview then
    if z == 1 then overview_key(x, y) end
    draw()
    return
  end
  if y == 8 then
    if z == 1 then toolbar(x)
    elseif page_held and page_held.x == x then
      if page_held.here and not page_held.done then
        settings = not settings
        held = nil
      end
      page_held = nil
    end
    draw()
    return
  end
  if settings then
    if z == 1 then settings_key(x, y) end
    draw()
    return
  end
  if gpage then gen_key(x, y, z); draw(); return end
  local tr = tracks[cur]
  local zm = zoom()
  local k = kid(x, y)
  local deg = view_deg + ROWS - y
  local s0 = view_step + (x - 1) * zm
  if z == 1 then
    cue = nil
    if s0 >= tr.len then return end
    local n = note_for(cur, deg)
    if held then
      if held.y == y and x > held.x then
        local l, v = get_note(cur, held.step, held.deg)
        if l then
          set_note(cur, held.step, held.deg, math.min(MAX_LEN, s0 + zm - held.step), v)
          held.edited = true
        end
        skip_up[k] = true
      end
      draw(); return
    end
    local found = nil
    for s = s0, s0 + zm - 1 do
      if get_note(cur, s, deg) then found = s; break end
    end
    push_undo(cur)
    if found then
      held = { x = x, y = y, step = found, deg = deg, existed = true }
    else
      for s = s0 - 1, math.max(0, s0 - MAX_LEN), -1 do
        local l, v = get_note(cur, s, deg)
        if l then
          if s + l > s0 then set_note(cur, s, deg, s0 - s, v) end
          break
        end
      end
      set_note(cur, s0, deg, zm, DEFAULT_VEL)
      held = { x = x, y = y, step = s0, deg = deg, existed = false }
      if not playing and n then
        midi_note_on(n, DEFAULT_VEL, cur)
        held.preview = n
      end
    end
  else
    if skip_up[k] then skip_up[k] = nil; draw(); return end
    if held and held.x == x and held.y == y then
      if held.existed and not held.edited then
        set_note(cur, held.step, held.deg)
      end
      if held.preview then midi_note_off(held.preview, 0, cur) end
      held = nil
    end
  end
  draw()
end
event_midi = function(b1, b2, b3)
  if b1 == 0xFA or b1 == 0xFB then
    if playing and not external then stop() end
    if b1 == 0xFA or not playing then start(true) end
  elseif b1 == 0xFC then
    if external and playing then stop() end
  elseif b1 == 0xF8 then
    if playing and external then clock_tick() end
  end
end
function bpm(n) set_bpm(n); info() end
function clear(t) clear_clip(t); draw() end
function bright(n)
  BRIGHTNESS = math.max(0, math.min(15, n))
  grid_intensity(BRIGHTNESS)
end
P_LOADED = P_LOADED or {}
P_LOADED.keys = true
