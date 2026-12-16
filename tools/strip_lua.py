# Strip comments and blank lines from a Lua file (no strings in it contain "--").
import sys, re
src, dst = sys.argv[1], sys.argv[2]
out = ["-- " + open(src).readline().strip().lstrip("- ") + " (compact build: comments removed; full version in the repo)"]
for line in open(src):
    code = line.split("--", 1)[0].rstrip()
    if code.strip():
        out.append(code)
open(dst, "w").write("\n".join(out) + "\n")
