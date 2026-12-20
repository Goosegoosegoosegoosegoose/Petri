"""build.py: collects the grid and Tulip code for the browser version.
Run from anywhere:  python3 web/build.py   (writes web/petri-files.json and web/ipad.html)"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
grid = ["petri.lua"] + ["p_%s.lua" % n for n in
        "conf core draw keys link gen mix pages euclid eupage taxis taxpage resp".split()]
tulip = ["petri.py", "petri_draw.py", "petri_pages.py", "petri_euclid.py", "petri_taxis.py", "petri_xl.py",
         "petri_answer.py", "petri_response.py"]
out = [{"file": f, "text": (root / "grid" / f).read_text()} for f in grid]
out += [{"file": f, "text": (root / "tulip/petri" / f).read_text()} for f in tulip]
(root / "web/petri-files.json").write_text("[\n" + ",\n".join(json.dumps(x) for x in out) + "\n]\n")

# the iPad version: the same page, showing only Petri's screen, for the real grid
page = (root / "web/index.html").read_text()
for old, new in (('<html lang="en">', '<html lang="en" class="app real" data-theme="dark">'), ("<title>Petri in the browser</title>", "<title>Petri</title>"),
                 ('content="width=device-width, initial-scale=1"', 'content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover"')):
    assert page.count(old) == 1, old
    page = page.replace(old, new)
page = "".join(l for l in page.splitlines(True) if "fonts.googleapis" not in l and 'name="claude:search"' not in l)
(root / "web/ipad.html").write_text(page)
