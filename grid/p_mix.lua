-- p_mix.lua: the live mixer. Changes what each track plays without touching its
-- notes or settings, whatever engine plays it. The Tulip sends the levels
-- (a Launch Control XL 3, see "docs/Launch Control XL 3.md"). Part of petri.lua.
--
-- A track's levels are one number in mix[t], or nil while nothing is changed:
--   bits 0-4  notes    17 = all of them, 16 = only those on a 16th, ... 0 = silent
--   bits 5-7  repeat   0 = off, else a row of REP
--   bits 8-9  swing    ticks that every second 16th plays late (0-3)
--   bits 10-12 shorten  0 = as written, 7 = an eighth as long
-- Levels aren't saved: Petri always starts with everything played as written.
mix = {}
-- repeats: hits << 4 | ticks from one to the next (a 16th is 6)
local REP = { 2 << 4 | 3, 3 << 4 | 2, 4 << 4 | 3, 6 << 4 | 2 }
-- Which 16ths of a bar go last when a fader comes down: the 1 stays longest,
-- then 3, then 2 and 4, then the 8ths, then the rest.
local RANK = { 0, 8, 4, 9, 2, 10, 5, 11, 1, 12, 6, 13, 3, 14, 7, 15 }
local JOB = { [0] = { 0, 31, 17 }, { 5, 7, 4 }, { 8, 3, 3 }, { 10, 7, 7 } }   -- bit, mask, highest

function mix_set(job, t, v)
  local j = JOB[job]
  if not j or not tracks[t] then return end
  local m = mix[t] or 17
  m = m & ~(j[2] << j[1]) | clamp(v, 0, j[3]) << j[1]
  if m ~= 17 then mix[t] = m else mix[t] = nil end
end

-- called for every note about to play. true = it's dealt with here
function mix_note(t, n, v, gate)
  local m = mix[t]
  if not m then return false end
  local s, o = tick // 6 % 16, tick % 6
  if o == 5 then s, o = (s + 1) % 16, 0 end      -- a little early still counts
  if (o > 1 and 16 or RANK[s + 1]) >= m & 31 then return true end
  local late, r, hits, gap = 0, REP[m >> 5 & 7], 1, 0
  if s % 2 == 1 then late = m >> 8 & 3 end
  gate = math.max(1, gate * (8 - (m >> 10 & 7)) // 8)
  if r then
    hits, gap = r >> 4, r & 15
    gate = math.min(gate, gap - 1)
    drop_rest(t, n)                              -- the last note's repeats
  end
  for i = 0, hits - 1 do
    local at = late + i * gap
    if at == 0 then gen_sound(t, n, v, gate) else gen_later(t, tick + at, n, v, gate, true) end
  end
  return true
end

P_LOADED.mix = true
