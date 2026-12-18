-- p_draw.lua: Petri's drawing: piano roll, settings page, overview page,
-- toolbar. Part of petri.lua (see that file).

local function fill(c, y1, y2)
  for x = 1, COLS do for y = y1, y2 do led(x, y, c) end end
end

---------------------------------------------------------------- color test
local function draw_colors()
  -- top row: the main colors; rows 3-6: big blocks of the 8 track colors
  fill(C.off, 1, 8)
  local list = { C.white, C.tail, C.band, C.nav, C.set, C.set_on, C.play,
                 C.scale, C.scale_on, C.whitek, C.blackk, C.root_on, C.view, C.view_on,
                 C.tempo, C.tap }
  for i, c in ipairs(list) do led(i, 1, c) end
  led(1, 2, C.clip); led(2, 2, C.undo); led(3, 2, C.danger)
  for t = 1, NT do
    for y = 3, 6 do led(t * 2 - 1, y, TRACK_RGB[t]); led(t * 2, y, TRACK_RGB[t]) end
  end
  grid_refresh()
end

---------------------------------------------------------------- toolbar
local function draw_toolbar()
  for t = 1, NT do
    local c = tracks[t].mute and dim(TRACK_RGB[t], 0.12) or TRACK_RGB[t]
    if t == cur and pulse then c = C.white end
    led(t, 8, c)
  end
  for x, p in pairs({ [K_TAX] = "tax", [K_EUC] = "eu" }) do
    local c = C.off
    if PAGES and PAGES[p] then   -- bright = open, medium = it plays this track
      c = (gpage == p) and GC[p] or dim(GC[p], tracks[cur].eng == p and 0.5 or 0.15)
    end
    led(x, 8, c)
  end
  -- arrows: dim when they can't do anything
  local page = COLS * zoom()
  for x = K_NAV_L, K_NAV_U do
    local ok = true
    if gpage and not settings then ok = gen_can(x)
    elseif x == K_NAV_L then ok = view_step > 0
    elseif x == K_NAV_R then ok = view_step + page < tracks[cur].len end
    led(x, 8, ok and C.nav or dim(C.nav, 0.15))
  end
  led(K_SET, 8, settings and C.set_on or C.set)
  local pc = dim(C.play, 0.35)
  if playing then
    pc = (gstep >= 0 and gstep % 4 == 0) and C.white or C.play
  end
  led(K_PLAY, 8, pc)
end

---------------------------------------------------------------- settings
-- root picker: piano layout. returns pitch class for (x, y) or nil
local BLACK_COLS = { [1] = 1, [2] = 3, [4] = 6, [5] = 8, [6] = 10 }  -- row 2
local WHITE_COLS = { 0, 2, 4, 5, 7, 9, 11 }                          -- row 3
function root_at(x, y)
  if y == 2 then return BLACK_COLS[x] end
  if y == 3 then return WHITE_COLS[x] end
  return nil
end

local function on_off(ok, c) return ok and c or dim(c, 0.15) end

local function draw_settings()
  fill(C.off, 1, ROWS)
  -- row 1: scales
  for i = 1, #SCALES do led(i, 1, i == SCALE and C.scale_on or C.scale) end
  -- rows 2-3: root, piano style
  for x = 1, 7 do
    for y = 2, 3 do
      local pc = root_at(x, y)
      if pc then
        local c = (y == 2) and C.blackk or C.whitek
        if pc == ROOT then c = C.root_on end
        led(x, y, c)
      end
    end
  end
  -- row 4: zoom (1-3), clip length (6-13)
  for i = 1, #ZOOMS do led(i, 4, i == zoom_i and C.view_on or C.view) end
  for i, len in ipairs(LENGTHS) do
    local c = C.view
    if len == tracks[cur].len then c = C.view_on
    elseif len < tracks[cur].len then c = dim(C.view_on, 0.5) end
    led(i + 5, 4, c)
  end
  -- row 5: octave down / up, tempo nudge, tap tempo
  led(K_OCT_D, 5, C.nav); led(K_OCT_U, 5, C.nav)
  for x, amt in pairs(TEMPO_KEYS) do
    local c = (amt == 1 or amt == -1) and C.tempo or dim(C.tempo, 0.5)
    led(x, 5, on_off(not external, c))
  end
  local tc = C.tap
  if external then tc = dim(C.tap, 0.15)
  elseif playing and gstep >= 0 and gstep % 4 == 0 then tc = C.white end
  led(K_TAP, 5, tc)
  -- row 6: copy, paste, double, undo, redo, bar copy / paste, clear
  led(K_COPY, 6, C.clip)
  led(K_PASTE, 6, on_off(clip_buf ~= nil, C.clip))
  led(K_DOUBLE, 6, on_off(tracks[cur].len * 2 <= MAX_LEN, C.clip))
  led(K_BCOPY, 6, C.clip)
  led(K_BPASTE, 6, on_off(bar_buf ~= nil, C.clip))
  led(K_UNDO, 6, on_off(#undo_st > 0, C.undo))
  led(K_REDO, 6, on_off(#redo_st > 0, C.undo))
  local cc = dim(C.danger, 0.4)
  if clear_armed then cc = pulse and C.white or C.danger end
  led(K_CLEAR, 6, cc)
  -- row 7: mutes
  for t = 1, NT do
    led(t, 7, tracks[t].mute and C.muted or TRACK_RGB[t])
  end
  if draw_engines then draw_engines() end   -- keys 14-16: the track's engine
end

---------------------------------------------------------------- piano roll
-- Navigation cues, shown for CUE_TIME seconds after a navigation key:
--   "bar"  (also on the settings page) row 1 is a map of the clip: one block per page, the page on
--          screen in the track's color, the others faint
--   "oct"  column 16 is an octave meter, lit from the bottom: 1 key = the
--          bottom row is in octave 1, 7 keys = octave 7
local function draw_cue(buf, color)
  if cue == "bar" then
    local page = COLS * zoom()
    local pages = (tracks[cur].len + page - 1) // page
    local w = COLS // pages
    local here = view_step // page
    local faint = dim(color, 0.1)
    for x = 1, COLS do
      local p = (x - 1) // w
      buf[kid(x, 1)] = (p == here) and color or (p < pages and faint or C.off)
    end
  else
    local n = note_for(cur, view_deg) or 0
    local oct = math.max(1, math.min(ROWS, n // 12 - 1))
    for y = 1, ROWS do
      buf[kid(COLS, y)] = (ROWS - y < oct) and C.nav or C.off
    end
  end
end

local roll_buf = {}   -- reused every redraw (saves memory)
local function draw_roll()
  local tr = tracks[cur]
  local color = TRACK_RGB[cur]
  if tr.eng then color = dim(color, 0.3) end     -- another engine plays this track
  local z = zoom()
  local buf = roll_buf

  -- background bands: root rows and 5th rows (kit rows on kit tracks),
  -- nothing past the clip's end
  local kit = KIT_TRACKS[cur]
  for y = 1, ROWS do
    local n = note_for(cur, view_deg + ROWS - y)
    local bg = C.off
    if n then
      if kit then
        if n >= kit.base and n < kit.base + kit.size then bg = C.band end
      else
        local pc = (n - ROOT) % 12
        if pc == 0 then bg = C.band elseif pc == 7 then bg = C.band5 end
      end
    end
    for x = 1, COLS do
      local s0 = view_step + (x - 1) * z
      buf[kid(x, y)] = (s0 < tr.len) and bg or C.off
    end
  end

  -- notes: tails first, then starts on top
  for pass = 1, 2 do
    for k, v in pairs(tr.notes) do
      local s = nk_step(k)
      local y = ROWS - (nk_deg(k) - view_deg)
      if y >= 1 and y <= ROWS then
        local xs = (s - view_step) // z + 1
        if pass == 1 then
          local xe = (s + (v & 255) - 1 - view_step) // z + 1
          for x = math.max(1, xs + 1), math.min(COLS, xe) do
            buf[kid(x, y)] = dim(color, 0.3)
          end
        elseif xs >= 1 and xs <= COLS then
          buf[kid(xs, y)] = color
        end
      end
    end
  end

  -- playhead: grey column, notes it's on flash white
  if playing and gstep >= 0 then
    local ps_ = gstep % tr.len
    if ps_ >= view_step then
      local px = (ps_ - view_step) // z + 1
      if px <= COLS then
        for y = 1, ROWS do
          local k = kid(px, y)
          buf[k] = (buf[k] == color) and C.white or C.tail
        end
      end
    end
  end

  -- while a note is held: a velocity meter across row 1 (row 7 if the held
  -- note is on row 1). Lit keys from the left = how loud: 1 key = softest,
  -- 16 keys = loudest.
  if held then
    local _, v = get_note(cur, held.step, held.deg)
    if v then
      local row = (held.y == 1) and ROWS or 1
      local n = math.max(1, (v * COLS + 126) // 127)
      for x = 1, COLS do buf[kid(x, row)] = (x <= n) and color or C.off end
    end
    buf[kid(held.x, held.y)] = C.white
  elseif cue then
    draw_cue(buf, color)
  end

  for y = 1, ROWS do
    for x = 1, COLS do led(x, y, buf[kid(x, y)]) end
  end
end

---------------------------------------------------------------- overview
-- All 8 tracks at once, one row each (track 8 on top, track 1 on the
-- bottom; set OV_REVERSE = false for track 1 on top). Each key is 8
-- steps (half a bar), so a row shows up to 128 steps. A key is in the
-- track's color if a note starts there, faint if the clip is empty there,
-- dark past the clip's end. Tap any key to jump there.
local ov_buf = {}
local function draw_overview()
  for t = 1, NT do
    local tr = tracks[t]
    local color = TRACK_RGB[t]
    local faint = tr.mute and C.off or dim(color, 0.08)
    for x = 1, COLS do
      ov_buf[x] = ((x - 1) * OV_STEPS < tr.len) and faint or C.off
    end
    for k, _ in pairs(tr.notes) do
      local s = nk_step(k)
      if s < tr.len then
        local x = s // OV_STEPS + 1
        if x <= COLS then ov_buf[x] = tr.mute and dim(color, 0.2) or color end
      end
    end
    if playing and gstep >= 0 then
      local x = (gstep % tr.len) // OV_STEPS + 1
      if x <= COLS then ov_buf[x] = (ov_buf[x] == color) and C.white or C.tail end
    end
    -- mark the part of the selected track that's on the main page
    if t == cur and pulse then
      local x1 = view_step // OV_STEPS + 1
      local x2 = (view_step + COLS * zoom() - 1) // OV_STEPS + 1
      for x = x1, math.min(COLS, x2) do
        if ov_buf[x] == faint then ov_buf[x] = dim(color, 0.3) end
      end
    end
    for x = 1, COLS do led(x, ov_row(t), ov_buf[x]) end
  end
end

---------------------------------------------------------------- draw
function draw()
  if show_levels then draw_colors(); return end
  if cue and get_time() - cue_at >= CUE_TIME then cue = nil end
  if overview then
    draw_overview()
  else
    if settings then
      draw_settings()
      if cue == "bar" then   -- so you can see which bar you're on here too
        draw_cue(roll_buf, TRACK_RGB[cur])
        for x = 1, COLS do led(x, 1, roll_buf[kid(x, 1)]) end
      end
    elseif gpage then gen_draw()
    else
      draw_roll()
    end
    draw_toolbar()
  end
  grid_refresh()
  send_state()
end

function colors() show_levels = true; draw() end
function redraw() show_levels = false; draw() end

P_LOADED = P_LOADED or {}
P_LOADED.draw = true
