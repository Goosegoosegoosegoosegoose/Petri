"""build.py: collects the grid and Tulip code for the browser version.
Run from anywhere:  python3 web/build.py   (writes web/petri-files.json)"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
grid = ["petri.lua"] + ["p_%s.lua" % n for n in
        "conf core draw keys link gen mix pages euclid eupage taxis taxpage resp".split()]
tulip = ["petri.py", "petri_draw.py", "petri_pages.py", "petri_euclid.py", "petri_taxis.py", "petri_xl.py",
         "petri_answer.py", "petri_response.py"]
out = [{"file": f, "text": (root / "grid" / f).read_text()} for f in grid]
out += [{"file": f, "text": (root / "tulip/petri" / f).read_text()} for f in tulip]
(root / "web/petri-files.json").write_text("[\n" + ",\n".join(json.dumps(x) for x in out) + "\n]\n")
