-- p_mix.lua: the live mixer. Changes what each track plays without touching its (compact build: comments removed; full version in the repo)
mix = {}
local REP = { 2 << 4 | 3, 3 << 4 | 2, 4 << 4 | 3, 6 << 4 | 2 }
local RANK = { 0, 8, 4, 9, 2, 10, 5, 11, 1, 12, 6, 13, 3, 14, 7, 15 }
local JOB = { [0] = { 0, 31, 17 }, { 5, 7, 4 }, { 8, 3, 3 }, { 10, 7, 7 } }
function mix_set(job, t, v)
  local j = JOB[job]
  if not j or not tracks[t] then return end
  local m = mix[t] or 17
  m = m & ~(j[2] << j[1]) | clamp(v, 0, j[3]) << j[1]
  if m ~= 17 then mix[t] = m else mix[t] = nil end
end
function mix_note(t, n, v, gate)
  local m = mix[t]
  if not m then return false end
  local s, o = tick // 6 % 16, tick % 6
  if o == 5 then s, o = (s + 1) % 16, 0 end
  if (o > 1 and 16 or RANK[s + 1]) >= m & 31 then return true end
  local late, r, hits, gap = 0, REP[m >> 5 & 7], 1, 0
  if s % 2 == 1 then late = m >> 8 & 3 end
  gate = math.max(1, gate * (8 - (m >> 10 & 7)) // 8)
  if r then
    hits, gap = r >> 4, r & 15
    gate = math.min(gate, gap - 1)
    drop_rest(t, n)
  end
  for i = 0, hits - 1 do
    local at = late + i * gap
    if at == 0 then gen_sound(t, n, v, gate) else gen_later(t, tick + at, n, v, gate, true) end
  end
  return true
end
P_LOADED.mix = true
