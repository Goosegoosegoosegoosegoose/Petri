-- p_core.lua: Petri's engine: state, notes, saving, clock, undo, clip (compact build: comments removed; full version in the repo)
HAS_RGB = (grid_led_rgb ~= nil)
function rgb_on() return HAS_RGB end
function led(x, y, c)
  c = c or C.off
  if HAS_RGB then
    grid_led_rgb(x, y, (c >> 24) & 255, (c >> 16) & 255, (c >> 8) & 255)
  else
    grid_led(x, y, c & 255)
  end
end
function dim(c, f)
  f = f or 0.25
  local fl = math.floor
  return (fl(((c >> 24) & 255) * f) << 24) | (fl(((c >> 16) & 255) * f) << 16)
       | (fl(((c >> 8) & 255) * f) << 8) | 1
end
tracks = {}
for t = 1, NT do tracks[t] = { len = 16, mute = false, notes = {}, view = 14 } end
cur        = 1
view_step  = 0
zoom_i     = 1
view_deg   = 14
playing    = false
external   = false
tick       = 0
gstep      = -1
on_notes   = {}
held       = nil
skip_up    = {}
settings   = false
overview   = false
pulse      = false
dirty      = false
last_edit  = 0
show_levels = false
cue        = nil
cue_at     = 0
clear_armed = nil
function zoom() return ZOOMS[zoom_i] end
function kid(x, y) return (y - 1) * 16 + x end
function show_cue(c) cue = c; cue_at = get_time() end
function ov_row(t) return OV_REVERSE and (NT + 1 - t) or t end
function changed()
  dirty = true; last_edit = get_time()
end
function deg_note(d)
  if d < 0 then return nil end
  local sc = SCALES[SCALE].s
  local n = #sc
  local note = BASE_NOTE + ROOT + (d // n) * 12 + sc[d % n + 1]
  if note > 127 then return nil end
  return note
end
function note_for(t, d)
  local kit = KIT_TRACKS[t]
  if kit then
    local n = kit.base + d - 14
    if n < 0 or n > 127 then return nil end
    return n
  end
  return deg_note(d)
end
function clamp_view()
  if view_deg < 0 then view_deg = 0 end
  while view_deg > 0 and note_for(cur, view_deg + ROWS - 1) == nil do
    view_deg = view_deg - 1
  end
  local page = COLS * zoom()
  local len = tracks[cur].len
  view_step = (view_step // page) * page
  if view_step >= len then view_step = ((len - 1) // page) * page end
  if view_step < 0 then view_step = 0 end
end
function nk(s, d) return (s << 7) | d end
function nk_step(k) return k >> 7 end
function nk_deg(k) return k & 127 end
function get_note(t, s, d)
  local v = tracks[t].notes[(s << 7) | d]
  if v then return v & 255, v >> 8 end
end
function set_note(t, s, d, l, v)
  local k, e = (s << 7) | d, l and (l | (v << 8)) or nil
  tracks[t].notes[k] = e
  changed()
  if link_note then link_note(t, k, e) end
end
local function on_ch(o) return ((o >> 7) & 15) + 1 end
local function on_remove(i)
  local last = #on_notes
  on_notes[i] = on_notes[last]
  on_notes[last] = nil
end
function note_off_all(ch)
  for i = #on_notes, 1, -1 do
    local o = on_notes[i]
    if ch == nil or on_ch(o) == ch then
      midi_note_off(o & 127, 0, on_ch(o))
      on_remove(i)
    end
  end
end
function play_note(n, v, ch, off)
  local key = n | ((ch - 1) << 7)
  for i = #on_notes, 1, -1 do
    if on_notes[i] & 2047 == key then
      midi_note_off(n, 0, ch)
      on_remove(i)
    end
  end
  midi_note_on(n, v, ch)
  on_notes[#on_notes + 1] = key | (off << 11)
end
function pack(t)
  local a = {}
  for k, v in pairs(tracks[t].notes) do a[#a + 1] = k | (v << 14) end
  return { len = tracks[t].len, a = a }
end
function unpack_into(t, p)
  local notes = {}
  for i = 1, #p.a do
    local e = p.a[i]
    notes[e & 16383] = e >> 14
  end
  tracks[t].notes = notes
  tracks[t].len = p.len
  note_off_all(t)
  changed()
  link_dirty = true
end
undo_st, redo_st = {}, {}
function push_undo(t)
  local p = pack(t)
  p.t = t
  undo_st[#undo_st + 1] = p
  if #undo_st > UNDO_LEVELS then table.remove(undo_st, 1) end
  for i = #redo_st, 1, -1 do redo_st[i] = nil end
end
local function go_to(t)
  if t ~= cur then
    tracks[cur].view = view_deg
    cur = t
    view_deg = tracks[cur].view
  end
  clamp_view()
end
local function swap(from, to, word)
  local p = table.remove(from)
  if not p then ps("nothing to %s", word); return end
  local now = pack(p.t)
  now.t = p.t
  to[#to + 1] = now
  unpack_into(p.t, p)
  held = nil
  go_to(p.t)
  ps("%s: track %d", word, p.t)
end
function undo() swap(undo_st, redo_st, "undo") end
function redo() swap(redo_st, undo_st, "redo") end
clip_buf = nil
function copy_clip()
  clip_buf = pack(cur)
  clip_buf.view = view_deg
  ps("copied track %d (%d notes, %d steps)", cur, #clip_buf.a, clip_buf.len)
end
function paste_clip()
  if not clip_buf then ps("nothing copied yet"); return end
  push_undo(cur)
  unpack_into(cur, clip_buf)
  if clip_buf.view and not KIT_TRACKS[cur] then view_deg = clip_buf.view end
  clamp_view()
  ps("pasted into track %d", cur)
end
bar_buf = nil
local function bar_range()
  return view_step, math.min(COLS * zoom(), tracks[cur].len - view_step)
end
function copy_bar()
  local s0, w = bar_range()
  local a = {}
  for k, v in pairs(tracks[cur].notes) do
    local s = nk_step(k) - s0
    if s >= 0 and s < w then
      local l = math.min(v & 255, w - s)
      a[#a + 1] = nk(s, nk_deg(k)) | ((l | (v >> 8 << 8)) << 14)
    end
  end
  bar_buf = { w = w, t = cur, view = view_deg, a = a }
  show_cue("bar")
  ps("copied steps %d-%d of track %d (%d notes)", s0 + 1, s0 + w, cur, #a)
end
function paste_bar()
  if not bar_buf then ps("no bar copied yet"); return end
  push_undo(cur)
  local notes = tracks[cur].notes
  local s0, w = bar_range()
  w = math.min(w, bar_buf.w)
  local first = {}
  for _, e in ipairs(bar_buf.a) do
    local s, d = nk_step(e & 16383), nk_deg(e & 16383)
    if s < w and s < (first[d] or w) then first[d] = s end
  end
  for k, v in pairs(notes) do
    local s, d = nk_step(k), nk_deg(k)
    if s >= s0 and s < s0 + w then
      notes[k] = nil
    elseif s < s0 and first[d] and s + (v & 255) > s0 + first[d] then
      notes[k] = (s0 + first[d] - s) | (v >> 8 << 8)
    end
  end
  for _, e in ipairs(bar_buf.a) do
    local s, v = nk_step(e & 16383), e >> 14
    if s < w then
      notes[nk(s0 + s, nk_deg(e & 16383))] = math.min(v & 255, w - s) | (v >> 8 << 8)
    end
  end
  changed()
  link_dirty = true
  if bar_buf.t ~= cur and not KIT_TRACKS[cur] then view_deg = bar_buf.view; clamp_view() end
  show_cue("bar")
  ps("pasted into steps %d-%d of track %d", s0 + 1, s0 + w, cur)
end
function double_clip()
  local tr = tracks[cur]
  if tr.len * 2 > MAX_LEN then ps("track %d is already %d steps", cur, tr.len); return end
  push_undo(cur)
  local len = tr.len
  local add = {}
  for k, v in pairs(tr.notes) do
    if nk_step(k) < len then add[#add + 1] = nk(nk_step(k) + len, nk_deg(k)) | (v << 14) end
  end
  for _, e in ipairs(add) do tr.notes[e & 16383] = e >> 14 end
  tr.len = len * 2
  changed()
  link_dirty = true
  ps("track %d doubled to %d steps", cur, tr.len)
end
function clear_clip(t)
  t = t or cur
  push_undo(t)
  tracks[t].notes = {}
  note_off_all(t)
  changed()
  link_dirty = true
  ps("cleared track %d (undo brings it back)", t)
end
SONG_FILE = "petri_song.txt"
local OLD_PSET = "pset_petri_1.lua"
local B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local ENC, DEC = {}, {}
for i = 1, 64 do local b = B64:byte(i); ENC[i - 1] = b; DEC[b] = i - 1 end
function glue(a, sep)
  local function n(i) return a[i] or "" end
  return n(1) .. sep .. n(2) .. sep .. n(3) .. sep .. n(4) .. sep .. n(5) .. sep
    .. n(6) .. sep .. n(7) .. sep .. n(8) .. sep .. n(9) .. sep .. n(10) .. sep
end
local cbuf = {}
function save()
  local schar, fmt, unpack = string.char, string.format, table.unpack
  local lines = { fmt("3 %d %d %d\n", BPM, ROOT, SCALE) }
  for t = 1, NT do
    local tr = tracks[t]
    local parts = { "" }
    local n, c = 0, 0
    for k, v in pairs(tr.notes) do
      local e = k | (v << 14)
      cbuf[n + 1] = ENC[e & 63]; cbuf[n + 2] = ENC[(e >> 6) & 63]
      cbuf[n + 3] = ENC[(e >> 12) & 63]; cbuf[n + 4] = ENC[(e >> 18) & 63]
      cbuf[n + 5] = ENC[(e >> 24) & 63]
      n, c = n + 5, c + 1
      if n == 200 then parts[#parts + 1] = schar(unpack(cbuf, 1, 200)); n = 0 end
    end
    if n > 0 then parts[#parts + 1] = schar(unpack(cbuf, 1, n)) end
    parts[1] = fmt("%d %d %d ", tr.len, tr.mute and 1 or 0, c)
    parts[#parts + 1] = "\n"
    lines[t + 1] = table.concat(parts)
  end
  pcall(collectgarbage)
  fs_write_file(SONG_FILE, glue(lines, ""))
  dirty = false
end
local function load_v2(s)
  local nxt = s:gmatch("%d+")
  local function num() return tonumber(nxt()) end
  if num() ~= 2 then return false end
  BPM, ROOT, SCALE = num(), num(), num()
  for t = 1, NT do
    local tr = tracks[t]
    tr.len = num()
    tr.mute = num() == 1
    local notes = {}
    for _ = 1, num() do
      local e = num()
      notes[e & 16383] = e >> 14
    end
    tr.notes = notes
  end
  return true
end
local function load_song(s)
  local z = s:find("\0", 1, true)
  if z then s = s:sub(1, z - 1) end
  local ver, bpm, root, scale, pos = s:match("^(%d+) (%d+) (%d+) (%d+)\n()")
  if not ver then return load_v2(s) end
  if ver ~= "3" then return false end
  BPM, ROOT, SCALE = tonumber(bpm), tonumber(root), tonumber(scale)
  local byte = string.byte
  for t = 1, NT do
    local len, mute, c, p = s:match("^(%d+) (%d+) (%d+) ()", pos)
    if not len then return false end
    local tr = tracks[t]
    tr.len, tr.mute = tonumber(len), mute == "1"
    local notes = {}
    for i = 0, tonumber(c) - 1 do
      local b1, b2, b3, b4, b5 = byte(s, p + i * 5, p + i * 5 + 4)
      local e = DEC[b1] | (DEC[b2] << 6) | (DEC[b3] << 12) | (DEC[b4] << 18) | (DEC[b5] << 24)
      notes[e & 16383] = e >> 14
    end
    tr.notes = notes
    pos = p + tonumber(c) * 5 + 1
  end
  return true
end
function load_pattern()
  local s = fs_read_file(SONG_FILE)
  if s then
    local ok, good = pcall(load_song, s)
    s = nil
    if not (ok and good) then
      ps("petri: couldn't read %s, starting empty", SONG_FILE)
      for t = 1, NT do tracks[t].notes = {}; tracks[t].len = 16 end
    end
  elseif fs_remove_file then
    fs_remove_file(OLD_PSET)
  end
  dirty = false
end
local function do_step()
  gstep = tick // 6
  for i = #on_notes, 1, -1 do
    local o = on_notes[i]
    if (o >> 11) <= gstep then
      midi_note_off(o & 127, 0, ((o >> 7) & 15) + 1)
      local last = #on_notes
      on_notes[i] = on_notes[last]
      on_notes[last] = nil
    end
  end
  for t = 1, NT do
    local tr = tracks[t]
    if not tr.mute and not tr.eng then
      local notes = tr.notes
      local base = (gstep % tr.len) << 7
      for d = 0, 127 do
        local v = notes[base | d]
        if v then
          local n = note_for(t, d)
          if n and not (gen_roll and gen_roll(t, n, v >> 8, v & 255))
            and not (mix_note and mix_note(t, n, v >> 8, (v & 255) * 6)) then
            play_note(n, v >> 8, t, gstep + (v & 255))
          end
        end
      end
    end
  end
end
function clock_tick()
  local step = tick % 6 == 0
  if next_bar and tick % 96 == 0 then next_bar() end
  if step then do_step() end
  if gen_tick then gen_tick() end
  if step then
    if link_step then link_step() end
    draw()
  end
  tick = tick + 1
end
clk = metro.init(function()
  if CLOCK_OUT then midi_tx(0xF8) end
  clock_tick()
end, 60 / (BPM * 24))
function start(ext)
  note_off_all()
  tick, gstep = 0, -1
  playing, external = true, ext
  if not ext then
    if CLOCK_OUT then midi_tx(0xFA) end
    clk:start(60 / (BPM * 24))
  end
  draw()
end
function stop()
  if not external then
    clk:stop()
    if CLOCK_OUT then midi_tx(0xFC) end
  end
  playing = false
  note_off_all()
  gstep = -1
  if dirty then save() end
  draw()
end
function set_bpm(n, quiet)
  BPM = math.max(20, math.min(300, math.floor(n + 0.5)))
  clk.time = 60 / (BPM * 24)
  changed()
  if not quiet then ps("%d bpm", BPM) end
end
local taps, ntaps = {}, 0
function tap()
  local now = get_time()
  if ntaps > 0 and now - taps[ntaps] > 2 then ntaps = 0 end
  if ntaps == 4 then
    for i = 1, 3 do taps[i] = taps[i + 1] end
    ntaps = 3
  end
  ntaps = ntaps + 1
  taps[ntaps] = now
  if ntaps >= 2 and taps[ntaps] > taps[1] then
    set_bpm(60 * (ntaps - 1) / (taps[ntaps] - taps[1]))
  else
    ps("tap again to set the tempo")
  end
end
local last_state, sent = {}, 0
local function state_cc(cc, v)
  if last_state[cc] ~= v and sent < 6 then
    midi_cc(cc, v, STATE_CH)
    last_state[cc] = v
    sent = sent + 1
  end
end
function resend_state() last_state = {} end
function send_state()
  if not STATE_OUT then return end
  sent = 0
  local page = settings and 1 or (overview and 2 or (gpage and 2 + PAGES[gpage].eng or 0))
  state_cc(100, SCALE); state_cc(101, ROOT); state_cc(102, cur)
  if page > 2 and page ~= last_state[103] and gen_state_reset then gen_state_reset() end
  state_cc(103, page); state_cc(104, zoom_i)
  state_cc(105, BPM // 128); state_cc(106, BPM % 128)
  state_cc(107, tracks[cur].len // 16); state_cc(108, playing and 1 or 0)
  state_cc(109, view_step // (COLS * zoom()) + 1); state_cc(110, view_deg)
  if pats then
    state_cc(60, pat_sel or 0); state_cc(61, pat or 0); state_cc(62, pat_next or 0)
  end
  local m = 0
  for t = 1, NT do if tracks[t].mute then m = m | (1 << (t - 1)) end end
  state_cc(118, m & 127)
  state_cc(119, (PAGES and PAGES.rsp and 64 or 0) | (m >> 7) | (external and 2 or 0) | (clip_buf and 4 or 0) | (bar_buf and 8 or 0)
    | ((PAGES and tracks[cur].eng) and PAGES[tracks[cur].eng].eng << 4 or 0))
end
P_LOADED = P_LOADED or {}
P_LOADED.core = true
