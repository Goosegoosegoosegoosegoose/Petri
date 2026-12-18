-- p_link.lua: Petri's link to the Tulip (screen and knobs). Part of
-- petri.lua (see that file). Every message is in "docs/Petri Tulip Link.md".
-- All of it is on MIDI channel 16. Nothing here runs until a Tulip says
-- hello, so Petri works the same without one.

link_on    = false   -- a Tulip is listening
link_dirty = false   -- the selected track changed a lot: send all its notes
local stepped = false         -- a step just played
local LINK_VER = 1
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
    link_dirty = true
  end
  midi_cc(50, LINK_VER, 16)           -- "I'm here", every time
  if not link_on then link_on = true; link_m:start() end
end

---------------------------------------------------------------- knobs
local last_len = -10   -- turning the length knob is one undo step, not twenty

local KNOB = {
  [52] = function(d) if not external then set_bpm(BPM + d, true) end end,
  [53] = function(d)
    local t = math.max(1, math.min(NT, cur + d))
    if t ~= cur then select_track(t) end
  end,
  [54] = function(d) view_step = view_step + d * COLS * zoom(); clamp_view(); show_cue("bar") end,
  [55] = function(d) view_deg = view_deg + d; clamp_view(); show_cue("oct") end,
  [56] = function(d) SCALE = math.max(1, math.min(#SCALES, SCALE + d)); changed(); clamp_view() end,
  [57] = function(d) ROOT = (ROOT + d) % 12; changed(); clamp_view() end,
  [58] = function(d) zoom_i = math.max(1, math.min(#ZOOMS, zoom_i + d)); clamp_view() end,
  [59] = function(d)
    local i = math.max(1, math.min(#LENGTHS, tracks[cur].len // 16 + d))
    if LENGTHS[i] == tracks[cur].len then return end
    local now = get_time()
    if now - last_len > 2 then push_undo(cur) end
    last_len = now
    tracks[cur].len = LENGTHS[i]; changed(); clamp_view()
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
}

local function from_tulip(cc, v)
  if cc == 50 then hello(v); return end
  if cc ~= 51 and not KNOB[cc] then return end
  if held and cc ~= 52 and not (cc == 51 and v == 1) then return end   -- mid-edit on the grid
  if cc == 51 then
    if ACTION[v] then ACTION[v]()
    elseif v == 9 and gen_open then        -- piano roll -> EUC -> Taxis
      gen_open((not gpage and PAGES.eu) and "eu" or (gpage ~= "tax" and PAGES.tax) and "tax" or nil)
    elseif v == 10 and set_engine and not settings then set_engine(gpage)   -- this page's engine
    elseif gpage and v > 10 and v < 19 then gen_pick_tab(v - 10) end
  elseif gpage and not settings and not overview then gen_knob(cc - 51, v - 64)
  else
    KNOB[cc](v - 64)
  end
  draw()
end

local other_midi = event_midi
event_midi = function(b1, b2, b3)
  if b1 == 0xBF then from_tulip(b2, b3) else other_midi(b1, b2, b3) end
end

P_LOADED = P_LOADED or {}
P_LOADED.link = true
