# petri_answer.py - works out Petri's answers (the Response engine). Only
# music in here: petri_response.py connects it to the grid and the screen.
#
# Times are clock ticks since the start: 6 = a 16th, 24 = a beat, 96 = a bar.
# Pitches are rows: steps of the scale, so every answer is in the scale.
# A note is [start, row, velocity, length].
#
# Styles:  1 ANSWER   your rhythm and opening, but the end comes home to the root
#          2 ECHO     what you played, changed by the settings
#          3 CANON    each note comes back later, while you play on
#          4 COUNTER  a second line, against yours, as you play

import random

# the settings, numbered as in grid/p_resp.lua
(STYLE, WAIT, INTERVAL, SHAPE, DENSITY, RESOLVE, VARIATION, REGISTER,
 LENGTH, RHYTHM, MANNERS, START, SOUND, LOUD, OCTAVE) = range(1, 16)
DEFAULTS = {STYLE: 1, WAIT: 8, INTERVAL: 0, SHAPE: 0, DENSITY: 0, RESOLVE: 6, VARIATION: 2,
            REGISTER: 0, LENGTH: 0, RHYTHM: 0, MANNERS: 1, START: 1, SOUND: 0, LOUD: 0, OCTAVE: 2}
BARS = (0, 1, 2, 4, 8)              # what the call length setting means
# how important each 16th of a bar is: 0 = the first beat (as in p_mix.lua)
RANK = (0, 8, 4, 9, 2, 10, 5, 11, 1, 12, 6, 13, 3, 14, 7, 15)
KIT = range(14, 20)                 # the drum track's six rows
MAX = 64                            # notes in a call
AHEAD = 24                          # send answers this many ticks early

def near16(t):
    return int(t + 3) // 6 * 6

class Answerer:
    def __init__(self, note, command, turn):
        """note(at, row, velocity, length) plays a note (length 0 = until
        command(6, 1)), command(2, 1) stops everything, turn(n) says whose turn
        it is: 0 yours, 1 hearing you, 2 answering, 3 both."""
        self.note, self.command, self.say_turn = note, command, turn
        self.s = dict(DEFAULTS)
        self.scale = (0, 2, 3, 5, 7, 8, 10)
        self.kit = False             # the answer goes to the drum track
        self.turn = 0
        self.last_call, self.last_answer = [], []
        self.reset()

    def reset(self):                 # Petri stopped or started
        self.call = []               # being played now
        self.held = {}               # row: [the note, when it really started, its answer]
        self.out = []                # answers still to be sent
        self.ends = 0                # when the answer is over
        self.quiet = 0               # when you let go of the last note
        self.prev = None             # counterpoint: your last row, Petri's last row
        self.prev_at = -1000
        self.tied = False
        self.set_turn(0)

    def set_turn(self, n):
        if n != self.turn:
            self.turn = n
            self.say_turn(n)

    def together(self):
        return self.s[STYLE] > 2

    # -------------------------------------------------------- what you play
    def on(self, now, row, vel):
        if row in self.held:
            self.off(now, row)
        n = [near16(now), row, vel, None]
        if self.together():
            if len(self.call) >= MAX:
                del self.call[0]
            if self.last_answer and self.call and now - self.prev_at > 384:
                self.call, self.last_answer = [], []     # a new tune: forget the old one
            self.call.append(n)
            a = None
            if self.s[STYLE] == 3:
                a = self.canon(n)
            elif now - self.prev_at > 2:                 # one answer for a chord
                a = self.counter(now, n)
            self.held[row] = [n, now, a]
            self.prev_at = now
            self.set_turn(3)
            return
        if self.turn == 2 and self.s[MANNERS]:
            self.hush()                                  # polite: stop and listen
        if len(self.call) < MAX:
            self.call.append(n)
        self.held[row] = [n, now, None]
        if self.turn != 2:
            self.set_turn(1)

    def off(self, now, row):
        h = self.held.pop(row, None)
        if not h:
            return
        n, start, a = h
        n[3] = max(3, min(127, int(now - start + 1.5) // 3 * 3))
        if a and a[3] is None:
            a[3] = n[3]
        self.quiet = now
        if self.tied and not self.held:
            self.tied = False
            self.command(6, 1)

    # -------------------------------------------------------- time passes
    def tick(self, now):
        s = self.s
        if not self.together() and self.call:
            bars = BARS[s[LENGTH]]
            start = int(self.call[0][0]) // 96 * 96
            if (not self.held and now - self.quiet >= s[WAIT] * 6) or (bars and now >= start + bars * 96):
                self.respond(now)
        for n in [n for n in self.out if n[0] <= now + (6 if n[3] is None else AHEAD)]:
            self.out.remove(n)
            self.note(n[0], n[1], n[2], n[3] or min(127, s[WAIT] * 6))
            if n[3] is None:
                n[3] = min(127, s[WAIT] * 6)             # canon: you still hold it
        if self.together():
            busy = self.held or self.out or now - self.prev_at < 96
            self.set_turn(3 if busy else 0)
        elif self.turn == 2 and not self.out and now >= self.ends:
            self.set_turn(1 if self.call else 0)

    # -------------------------------------------------------- taking turns
    def respond(self, now, soon=False):
        """Answers what's been played so far. soon = on the next beat."""
        if self.together():
            return
        if not self.call:
            return self.again(now)
        for row in list(self.held):
            self.off(now, row)
        self.last_call, self.call = self.call, []
        self.schedule(now, self.make(self.last_call), self.last_call[0][0], soon)

    def again(self, now, new=False):
        """The last answer once more, or a new one to the same call."""
        if self.together() or not self.last_call:
            return
        t0 = self.last_call[0][0]
        a = self.make(self.last_call) if new or not self.last_answer else [
            [n[0] - self.shift, n[1], n[2], n[3]] for n in self.last_answer]
        self.hush()
        self.schedule(now, a, t0, False)

    def schedule(self, now, a, t0, soon):
        # whole beats or bars later, so the answer sits on the beat like the call
        unit = 96 if self.s[START] and not soon else 24
        first = t0 + min(n[0] - t0 for n in a)
        k = -int(-(now + 4 - first) // unit)
        self.shift = max(1, k) * unit
        self.last_answer = [[n[0] + self.shift, n[1], n[2], n[3]] for n in a]
        self.out = list(self.last_answer)
        self.ends = max(n[0] + n[3] for n in self.out)
        self.set_turn(2)

    def hush(self):
        self.out = []
        self.ends = 0
        self.tied = False
        self.command(2, 1)
        if self.turn == 2:
            self.set_turn(1 if self.call else 0)

    # -------------------------------------------------------- making an answer
    def make(self, call):
        s, n = self.s, len(self.scale)
        t0 = call[0][0]
        a = [[c[0], c[1], c[2], c[3] or 6] for c in call]
        a = self.density(a, s[DENSITY])
        if s[SHAPE] & 1:                                 # upside down
            first = a[0][1]
            for x in a:
                x[1] = 2 * first - x[1]
        if s[SHAPE] & 2:                                 # backwards
            last = a[-1][0]
            for x in a:
                x[0] = t0 + last - x[0]
            a.sort(key=lambda x: x[0])
        for x in a:
            x[1] += s[INTERVAL]
        home = s[STYLE] == 1 and s[RESOLVE]
        self.vary(a, s[VARIATION], home, t0)
        if home:
            self.resolve(a, home, call)
        for x in a:
            if s[RHYTHM] == 1:                           # off the beat
                x[0] += 12
            elif s[RHYTHM] == 2:                         # half speed
                x[0], x[3] = t0 + (x[0] - t0) * 2, min(127, x[3] * 2)
            elif s[RHYTHM] == 3:                         # double speed
                x[0], x[3] = t0 + (x[0] - t0) // 2, max(3, x[3] // 2)
            x[1] = self.fit(x[1] + (0 if self.kit else s[REGISTER] * n))
            x[2] = self.loud(x[2])
        seen, out = set(), []                            # never the same note twice at once
        for x in a:
            if (x[0], x[1]) not in seen:
                seen.add((x[0], x[1]))
                out.append(x)
        return out

    def loud(self, v):
        return max(1, min(127, int(v * (1 + self.s[LOUD] * 0.15))))

    def fit(self, row):
        """Keeps a row in range: drums wrap around, notes move by octaves."""
        if self.kit:
            return KIT[0] + (row - KIT[0]) % len(KIT)
        n = len(self.scale)
        while row < 0:
            row += n
        while row > 8 * n - 1:
            row -= n
        return row

    def density(self, a, d):
        if d < 0 and len(a) > 1:                         # drop the least important
            keep = max(1, (len(a) * (5 + d) + 4) // 5)
            order = sorted(range(len(a)), key=lambda i:
                           (i != 0, i != len(a) - 1, RANK[a[i][0] // 6 % 16]))
            return [a[i] for i in sorted(order[:keep])]
        if d > 0:                                        # fill the gaps
            more = []
            for x, y in zip(a, a[1:]):
                gap = y[0] - x[0]
                if gap >= 12 and random.random() < d / 4:
                    at = x[0] + gap // 12 * 6
                    step = y[1] - x[1]
                    row = x[1] + step // 2 if abs(step) > 1 else x[1] + (0 if self.kit else 1)
                    x[3] = min(x[3], at - x[0])
                    more.append([at, row, max(1, x[2] * 4 // 5), 6])
            a = sorted(a + more, key=lambda x: x[0])
        return a

    def vary(self, a, v, home, t0):
        taken = {x[0] for x in a}
        for i, x in enumerate(a):
            if v:
                x[2] = max(1, min(127, x[2] + random.randint(-2 * v, 2 * v)))
            if i == 0 or (home and i == len(a) - 1) or random.random() >= v / 16:
                continue
            if random.random() < 0.7:
                x[1] += random.choice((-1, 1, -2, 2) if v > 4 else (-1, 1))
            else:
                at = x[0] + random.choice((-6, 6))
                if at > t0 and at not in taken:
                    taken.add(at)
                    x[0] = at
        a.sort(key=lambda x: x[0])

    def chord_rows(self):
        n = len(self.scale)
        return (0, 1, 3) if n == 5 else (0, 4, 7) if n == 12 else (0, 2, 4)

    def nearest(self, row, wanted):
        """The closest row that is one of these steps of the scale."""
        n = len(self.scale)
        for d in range(n + 1):
            for r in (row - d, row + d):
                if r % n in wanted:
                    return r
        return row

    def resolve(self, a, r, call):
        """Walks the last notes to the root (or, below 4, a note of its chord)."""
        if self.kit:
            a[-1][1] = KIT[0]                            # drums come home to the kick
            return
        s, n = self.s, len(self.scale)
        times = sorted({x[0] for x in a})
        groups = [[x for x in a if x[0] == t] for t in times]
        # the call already came home: turn the second half upside down, or the
        # answer would be a plain copy
        if call[-1][1] % n == 0 and not s[INTERVAL] and not s[SHAPE] and len(groups) > 2:
            half = groups[len(groups) // 2:]
            first = half[0][0][1]
            for g in half:
                for x in g:
                    x[1] = 2 * first - x[1]
        last = groups[-1]
        last.sort(key=lambda x: x[1])
        top = last[-1]
        goal = self.nearest(top[1], (0,) if r > 3 else self.chord_rows())
        prev = groups[-2][-1][1] if len(groups) > 1 else goal + 1
        top[1] = goal
        for i, x in enumerate(reversed(last[:-1])):      # a chord: chord notes below it
            x[1] = self.nearest(goal - 2 * (i + 1), self.chord_rows())
        for x in last:
            x[3] = max(x[3], 24 if r > 3 else 12)
        side = 1 if prev >= goal else -1                 # come in step by step
        for i in range(1, min(len(groups) - 1, 1 + r // 3)):
            g = groups[-1 - i]
            if len(g) == 1:
                g[0][1] = goal + side * i

    # -------------------------------------------------------- playing together
    def canon(self, n):
        s = self.s
        if s[DENSITY] < 0 and RANK[n[0] // 6 % 16] >= 16 * (5 + s[DENSITY]) // 5:
            return None
        row = n[1]
        if s[SHAPE] & 1:
            row = 2 * self.call[0][1] - row
        row += s[INTERVAL] + (0 if self.kit else s[REGISTER] * len(self.scale))
        if random.random() < s[VARIATION] / 32:
            row += random.choice((-1, 1))
        a = [n[0] + s[WAIT] * 6, self.fit(row), self.loud(n[2]), None]
        self.out.append(a)
        self.last_answer.append(a)
        del self.last_answer[:-MAX]
        return a

    def pitch(self, row):
        n = len(self.scale)
        return row // n * 12 + self.scale[row % n]

    def counter(self, now, call):
        """Picks a note that goes well with yours and moves the other way."""
        s, n, row = self.s, len(self.scale), call[1]
        if s[DENSITY] < 0 and RANK[call[0] // 6 % 16] >= 16 * (5 + s[DENSITY]) // 5:
            return None                                  # hold the last note
        fresh = self.prev is None or now - self.prev_at > 192
        strict = s[RESOLVE] / 8
        if self.kit:
            best = self.fit(row + 3)
        else:
            side = -1 if s[REGISTER] < 0 else 1          # below or above you
            far = (abs(s[REGISTER]) - (side < 0)) * n if s[REGISTER] else 0
            best, most = row, -1000
            for k in range(1, n + n // 2 + 1):
                own = row + side * (k + max(0, far))
                if own < 0 or own > 8 * n - 1:
                    continue
                gap = abs(self.pitch(own) - self.pitch(row)) % 12
                if gap in (3, 4, 8, 9):
                    score = 3
                elif gap in (0, 7):
                    score = 1.2
                else:
                    continue
                if not fresh:
                    mine, yours = own - self.prev[1], row - self.prev[0]
                    if mine * yours < 0:
                        score += 2.5 * strict            # the other way
                    elif mine * yours > 0 and gap in (0, 7) and gap == self.prev[2]:
                        score -= 6 * strict              # no parallel fifths or octaves
                    score -= 0.4 * max(0, abs(mine) - 1)
                    if mine == 0 and yours:
                        score -= 0.5
                score += random.random() * s[VARIATION] * 0.4
                if score > most:
                    best, most, best_gap = own, score, gap
            self.prev = (row, best, best_gap if most > -1000 else 0)
        if self.tied:
            self.command(6, 1)
        v = self.loud(call[2])
        self.note(int(now), best, v, 0)
        self.tied = True
        a = [call[0], best, v, None]
        self.last_answer.append(a)
        del self.last_answer[:-MAX]
        if s[DENSITY] > 0 and not self.kit and random.random() < s[DENSITY] / 4:
            x = [call[0] + 12, self.fit(best + (1 if best < row else -1)), max(1, v * 4 // 5), 6]
            self.out.append(x)
            self.last_answer.append(x)
        return a

    # -------------------------------------------------------- keeping it
    def clip(self):
        """Your call and the answer as one clip: (bars, [[step, row, velocity,
        steps long]]), or None."""
        call = self.call if self.together() else self.last_call
        notes = [list(x) for x in call + self.last_answer if x[3]]
        if not notes:
            return None
        end = max(x[0] + x[3] for x in notes)
        start = min(x[0] for x in notes) // 96 * 96
        if end - start > 768:                            # only the last 8 bars
            start = -int(-(end - 768) // 96) * 96
        bars = max(1, min(8, -int(-(end - start) // 96)))
        out = {}
        for at, row, vel, long in notes:
            step = (at - start) // 6
            if 0 <= step < bars * 16:
                out[(step, row)] = [step, row, vel, max(1, min(bars * 16 - step, (long + 3) // 6))]
        return bars, [out[k] for k in sorted(out)]
