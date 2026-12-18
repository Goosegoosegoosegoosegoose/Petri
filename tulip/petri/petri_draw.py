# petri_draw.py - draws in small pieces. While Python draws, the Tulip can't
# pass on notes or CV, so nothing is drawn right away: it goes on a list, and
# petri.py does a few milliseconds of it at a time (run), between the notes.

import tulip

jobs = []           # (function, its arguments), in order
done = 0            # how many of them are drawn
fresh = False       # the area was just cleared: wipe() has nothing to do
STRIP = 32768       # biggest piece, in pixels

def add(f, *a):
    jobs.append((f, a))

def bg_rect(x, y, w, h, c, full=0):
    if full and w * h > STRIP:
        n = max(1, STRIP // w)
        for i in range(0, h, n):
            jobs.append((tulip.bg_rect, (x, y + i, w, min(n, h - i), c, 1)))
    elif w > 0 and h > 0:
        jobs.append((tulip.bg_rect, (x, y, w, h, c, full)))

def bg_str(*a):
    jobs.append((tulip.bg_str, a))

def bg_line(*a):
    jobs.append((tulip.bg_line, a))

def bg_circle(*a):
    jobs.append((tulip.bg_circle, a))

def bg_roundrect(*a):
    jobs.append((tulip.bg_roundrect, a))

def bg_triangle(*a):
    jobs.append((tulip.bg_triangle, a))

def wipe(x, y, w, h):
    """Black, unless it's black already."""
    if not fresh:
        bg_rect(x, y, w, h, 0, 1)

def clear():
    """Forget what isn't drawn yet."""
    global jobs, done
    jobs, done = [], 0

def run(ms):
    """Draws for about this long. True when everything is drawn."""
    global done
    n = len(jobs)
    end = tulip.ticks_ms() + ms
    while done < n:
        f, a = jobs[done]
        done += 1
        f(*a)
        if tulip.ticks_ms() >= end and done < n:
            return False
    if n:
        clear()
    return True
