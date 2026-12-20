"""petri_parts.py: compiles Petri's grid files and writes them as C, for the firmware.
    python3 tools/petri_parts.py LUA32 OUT.c
LUA32: the firmware's own Lua built as a 32-bit program (see tools/mem32.lua)."""
import subprocess, sys, pathlib, tempfile
root = pathlib.Path(__file__).resolve().parent.parent
lua, out = sys.argv[1:3]
names = ["petri"] + ["p_" + n for n in "conf core draw keys link gen mix pages euclid eupage taxis taxpage resp".split()]
DUMP = 'local f = io.open(arg[1], "rb"); local s = f:read("a"); f:close(); local o = io.open(arg[2], "wb"); o:write(string.dump(assert(load(s, "=" .. arg[3])), true)); o:close()'
c = ['// made by tools/petri_parts.py in the Petri repo', '#include "petri_parts.h"']
tab = []
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / "dump.lua").write_text(DUMP)
    for n in names:
        subprocess.run([lua, d / "dump.lua", root / "grid" / (n + ".lua"), d / "x", n], check=True)
        b = (d / "x").read_bytes()
        c.append("static const uint8_t __attribute__((aligned(4))) %s[] = {%s};" % (n, ",".join(map(str, b))))
        tab.append('  {"%s", %s, %d},' % (n, n, len(b)))
        print("%-10s %6d" % (n, len(b)))
c += ["const petri_part_t petri_parts[] = {"] + tab + ["  {0, 0, 0},", "};", ""]
pathlib.Path(out).write_text("\n".join(c))
