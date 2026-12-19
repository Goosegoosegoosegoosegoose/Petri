-- p_link.lua: Petri's link to the Tulip (screen and knobs). Part of
-- petri.lua (see that file). Every message is in "docs/Petri Tulip Link.md".
-- All of it is on MIDI channel 16. Nothing here runs until a Tulip says
-- hello, so Petri works the same without one.

link_on    = false   -- a Tulip is listening
link_dirty = false   -- the selected track changed a lot: send all its notes
local stepped = false         -- a step just played
local LINK_VER = 3            -- sent as 2 the first time: "I know nothing yet".
                              -- 3 = this version takes key presses (68, 69)
local heard = 0               -- when the Tulip last said hello
local dtrack, dkey, dcount    -- the dump in progress: track, last key, notes sent
local dumping = false

-- one note = two messages: where it is, then length and velocity
-- (velocity 0 = the note is gone)
local function tx_note(k, v)
  midi_tx(0xAF, k >> 7, k & 127)
  midi_tx(0xAE, v and (v & 255) - 1 or 0, v and v >> 8 or 0)
end

-- called for every single edit (set_note)
function link_note(t, k, v)
  if not link_on or t ~= cur then return end
  if dumping or link_dirty or t ~= dtrack then link_dirty = true   -- start the dump over
  else tx_note(k, v) end
end

-- called on every step. The playhead goes out a moment later (link_tick), so
-- the step's notes have the queue to themselves.
function link_step() stepped = true end

-- Sends the selected track's notes a few at a time, because the grid can only
-- queue 16 MIDI messages at once.
local link_m
local function link_tick()
  if get_time() - heard > 6 then      -- the Tulip is gone
    link_on = false; dumping = false
    link_m:stop()
    return
  end
  if stepped then
    stepped = false
    if playing then
      local s = gstep % tracks[cur].len
      if gpage then s = PAGES[gpage].pos() or 127 end
      midi_cc(117, s, 16)
    end
    return
  end
  if playing and tick % 6 == 0 then return end   -- a step is about to play
  if resp_state and resp_state() then return end
  if gpage and gen_state() then return end
  if link_dirty or cur ~= dtrack then
    link_dirty = false
    dtrack, dkey, dcount, dumping = cur, nil, 0, true
    midi_cc(111, cur, 16)
  elseif dumping then
    local notes = tracks[dtrack].notes
    for _ = 1, 3 do
      local k, v = next(notes, dkey)
      if not k then
        dumping = false
        midi_cc(112, dcount & 127, 16)
        return
      end
      tx_note(k, v)
      dkey, dcount = k, dcount + 1
    end
  end
end
link_m = metro.init(link_tick, 0.02)

local function hello(v)
  heard = get_time()
  if v == 1 or not link_on then       -- 1 = the Tulip knows nothing yet
    resend_state()
    if gen_state_reset then gen_state_reset() end
    if resp_state then resp_state(true) end
    link_dirty = true
  end
  midi_cc(50, link_on and LINK_VER or 2, 16)   -- "I'm here", every time
  if not link_on then link_on = true; link_m:start() end
end

---------------------------------------------------------------- knobs
-- Fast turns go further, for settings with many values. A slow click is
-- always 1.
local last_turn, last_cc = 0, 0
local function faster(cc, d, span)
  local now = get_time()
  local quick = cc == last_cc and now - last_turn < 0.07
  last_turn, last_cc = now, cc
  return quick and (span > 60 and d * 5 or span > 30 and d * 2) or d
end

-- Their jobs are the same on every page. Left / right and up / down do what
-- the grid's arrow keys do.
local function on_page() return gpage and not settings and not overview end
local ORDER = { "eu", "tax", "rsp" }
-- the page d pages further (around = after the last one comes Biblion)
local function go_page(d, around)
  if not gen_open then return end
  local list, at = { false }, 1
  for _, p in ipairs(ORDER) do
    if PAGES[p] then list[#list + 1] = p end
    if p == gpage then at = #list end
  end
  at = at + d
  local p = list[around and (at - 1) % #list + 1 or clamp(at, 1, #list)] or nil
  if p ~= gpage or settings or overview then gen_open(p) end
end
pat_sel = nil                  -- the pattern knob: chosen, not playing yet

local KNOB = {
  [52] = function(d) if not external then set_bpm(BPM + faster(52, d, 50), true) end end,
  [53] = function(d)
    local t = math.max(1, math.min(NT, cur + d))
    if t ~= cur then select_track(t) end
  end,
  [54] = function(d)           -- left / right: tab or bar
    if on_page() then
      local t = clamp(gtab[gpage] + d, 1, #PAGES[gpage].tabs)
      if t ~= gtab[gpage] then gen_pick_tab(t) end
    else view_step = view_step + d * COLS * zoom(); clamp_view(); show_cue("bar") end
  end,
  [55] = function(d)           -- up / down: the last setting touched, or rows
    if on_page() then gen_updown(d, faster)
    else view_deg = view_deg + d; clamp_view(); show_cue("oct") end
  end,
  [56] = function(d) SCALE = math.max(1, math.min(#SCALES, SCALE + d)); changed(); clamp_view() end,
  [57] = function(d) ROOT = (ROOT + d) % 12; changed(); clamp_view() end,
  [58] = function(d) go_page(d) end,   -- page: Biblion, EUC, Taxis, Response
  [59] = function(d)           -- the next or last saved pattern. A push plays it
    if not pats then return end
    local i = pat_sel or pat or (d > 0 and 0 or 17)
    local to = i
    for _ = 1, math.abs(d) do
      repeat i = i + (d > 0 and 1 or -1) until i < 1 or i > 16 or pats[i]
      if pats[i] then to = i end
    end
    if pats[to] then pat_sel = to end
  end,
}

local ACTION = {
  function() if playing then stop() else start(false) end end,   -- 1
  function()                                                     -- 2 mute
    local tr = tracks[cur]
    tr.mute = not tr.mute
    if tr.mute then note_off_all(cur) end
    changed()
  end,
  function() copy_bar() end,      -- 3
  function() paste_bar() end,     -- 4
  function() undo() end,          -- 5
  function() redo() end,          -- 6
  function() double_clip() end,   -- 7
  function() settings = not settings; overview = false; clear_armed = nil end,   -- 8
  [19] = function() tap() end,
  [20] = function() if pat_sel then pat_pick(pat_sel) end end,
  [21] = function() if on_page() then gen_pick_tab(gtab[gpage]) end end,   -- its other half
}

local function from_tulip(cc, v)
  if cc == 50 then hello(v); return end
  if cc == 68 or cc == 69 then             -- a key pressed (or let go) on the Tulip's screen
    if not held then event_grid((v & 15) + 1, (v >> 4) + 1, cc == 68 and 1 or 0) end
    return
  end
  if cc < 51 or cc > 67 then return end
  if held and cc ~= 52 and not (cc == 51 and (v == 1 or v == 19)) then return end   -- mid-edit on the grid
  if cc > 59 then                          -- the open tab's 8 settings
    if on_page() then gen_knob(cc - 59, v - 64, faster) end
  elseif cc > 51 then KNOB[cc](v - 64)
  elseif ACTION[v] then ACTION[v]()
  elseif v == 9 then go_page(1, true)      -- Biblion -> EUC -> Taxis -> Response
  elseif v == 10 and set_engine and not settings then set_engine(gpage)   -- this page's engine
  elseif gpage and v > 10 and v < 19 then gen_pick_tab(v - 10) end
  draw()
end

-- The live mixer, on channel 15: CC = job * 8 + track - 1. Jobs 0-3 are levels
-- (p_mix.lua), 4 = mute (0 off, 1 on, 2 the other way), 5 = select the track.
local function from_mixer(cc, v)
  local job, t = cc >> 3, (cc & 7) + 1
  if job < 4 then
    if mix_set then mix_set(job, t, v) end
    return
  elseif job == 4 then
    local tr = tracks[t]
    if v == 2 then tr.mute = not tr.mute else tr.mute = v == 1 end
    if tr.mute then note_off_all(t) end
    changed()
  elseif job == 5 and not held then select_track(t) end
  draw()
end

local other_midi = event_midi
event_midi = function(b1, b2, b3)
  if b1 == 0xBF then from_tulip(b2, b3)
  elseif b1 == 0xBE then from_mixer(b2, b3)
  elseif b1 & 15 == 13 and b1 < 0xF0 then if resp_midi then resp_midi(b1, b2, b3) end   -- Response
  else other_midi(b1, b2, b3) end
end

P_LOADED = P_LOADED or {}
P_LOADED.link = true
