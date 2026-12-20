"""Tests "Use my real grid": a second browser page plays the part of the real grid
(its own Lua grid code), joined to the first by stand-in MIDI ports. Then offline."""
import http.server, threading, functools, sys, time
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 8131), functools.partial(H, directory="web")); threading.Thread(target=s.serve_forever, daemon=True).start()
bad = []
def check(ok, what):
    print("ok  " if ok else "FAIL", what)
    if not ok: bad.append(what)
PORTS = """
window.sent = [];
const mk = (name, id) => ({ name, id, state: 'connected', onmidimessage: null, send(d) { sent.push([name, ...d]); } });
window.gin = mk('FREEPOET Grid', 'g'); window.gout = mk('FREEPOET Grid', 'go'); window.other = mk('Nymphes', 'n'); window.oout = mk('Nymphes', 'no');
window.acc = { inputs: new Map([['n', other], ['g', gin]]), outputs: new Map([['no', oout], ['go', gout]]), onstatechange: null };
navigator.requestMIDIAccess = async () => acc;
"""
URL = "http://127.0.0.1:8131/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 1194, "height": 834})
    ipad = ctx.new_page(); ipad.add_init_script(PORTS); errs = []
    ipad.on("pageerror", lambda e: errs.append(str(e)))
    ipad.goto(URL); ipad.wait_for_function("()=>!document.getElementById('real').disabled", timeout=30000)
    grid = b.new_page(viewport={"width": 900, "height": 900}); grid.goto(URL); grid.wait_for_function("()=>!document.getElementById('real').disabled", timeout=30000)
    # the second page is only the grid: its Tulip is cut off, its messages go to the list "out"
    grid.evaluate("()=>{window.out=[]; const o=PG.tx; PG.tx=(a,b,c)=>{out.push([a,b,c]);}; TU.send=()=>true; }")
    ev = lambda lua: grid.evaluate('s=>{const {lua,lauxlib,to_luastring}=fengari;if(lauxlib.luaL_dostring(fengari.L,to_luastring(s)))throw Error(fengari.to_jsstring(lua.lua_tostring(fengari.L,-1)))}', lua)
    def join(ms):
        for _ in range(ms // 20):
            for m in ipad.evaluate("()=>sent.splice(0)"):
                if m[0] == "Nymphes": bad.append("sent to the wrong port"); continue
                ev("event_midi(%d,%d,%d)" % tuple(m[1:]))
            for m in grid.evaluate("()=>out.splice(0)"): ipad.evaluate("m=>gin.onmidimessage&&gin.onmidimessage({data:m})", m)
            ipad.wait_for_timeout(20)
    ipad.click("#real"); ipad.wait_for_timeout(300)
    check(ipad.input_value("#port") == "g", "finds the grid among other MIDI gear")
    ipad.screenshot(path="/tmp/real0.png")
    ev("for s = 0, 15, 4 do set_note(1, s, 16, 2, 100) end"); join(4000)
    check("Hearing" in ipad.inner_text("#heard"), "hears it")
    ipad.screenshot(path="/tmp/real1.png")
    px = lambda: ipad.evaluate("()=>{const d=document.getElementById('screen').getContext('2d').getImageData(0,0,1024,600).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]>200&&d[i+1]<80&&d[i+2]<80)n++;return n}")
    check(px() > 5000, "shows track 1 and its notes")
    def tap(x, y):
        r = ipad.evaluate("()=>{const r=document.getElementById('screen').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
        ipad.mouse.click(r[0] + x * r[2] / 1024, r[1] + y * r[3] / 600); join(1500)
    page = lambda: grid.evaluate("()=>{const {lua,to_luastring,to_jsstring}=fengari,L=fengari.L;lua.lua_getglobal(L,to_luastring('gpage'));const s=lua.lua_tostring(L,-1);const r=s?to_jsstring(s):null;lua.lua_pop(L,1);return r}")
    tap(772, 24); check(page() == "eu", "tapping EUCLID opens it on the grid"); ipad.screenshot(path="/tmp/real2.png")
    tap(860, 24); check(page() == "tax", "tapping TAXIS opens it on the grid")
    # unplugged
    ipad.evaluate("()=>{gin.state=gout.state='disconnected';acc.inputs.delete('g');acc.outputs.delete('go');acc.onstatechange()}"); ipad.wait_for_timeout(2600)
    ipad.screenshot(path="/tmp/real3.png"); check(ipad.evaluate("()=>document.getElementById('port').options.length") in (2,), "notices the unplugged grid")
    ipad.evaluate("()=>{gin.state=gout.state='connected';acc.inputs.set('g',gin);acc.outputs.set('go',gout);acc.onstatechange()}"); join(3500)
    check(ipad.input_value("#port") == "g" and page() == "tax" and "Hearing" in ipad.inner_text("#heard"), "comes back when it's plugged in again")
    ipad.click("#real"); ipad.wait_for_timeout(3000); check(ipad.is_visible("#grid"), "back to the pretend grid")
    check(not errs, "no errors " + str(errs[:2]))
    # ipad.html: opens by itself, only the screen
    app = ctx.new_page(); app.add_init_script(PORTS); app.on("pageerror", lambda e: errs.append("app " + str(e))); app.goto(URL.replace("index", "ipad"))
    app.wait_for_function("()=>document.getElementById('port').value=='g'", timeout=30000); old, ipad = ipad, app; join(3500)
    check("Hearing" in app.inner_text("#heard") and not app.is_visible("h1") and not app.is_visible("#grid"), "ipad.html connects by itself")
    app.screenshot(path="/tmp/app1.png"); tap(772, 24); check(page() == "eu", "ipad.html: tapping EUCLID opens it on the grid"); app.screenshot(path="/tmp/app2.png")
    for w, h, n in ((834, 1194, "tall"), (1366, 1024, "13"), (744, 600, "split")):
        app.set_viewport_size({"width": w, "height": h}); app.wait_for_timeout(200); app.screenshot(path=f"/tmp/app_{n}.png")
        check(app.evaluate("()=>document.documentElement.scrollHeight<=innerHeight&&document.documentElement.scrollWidth<=innerWidth&&document.getElementById('wire').getBoundingClientRect().bottom<=innerHeight+1"), f"fits {w} x {h}")
    ipad = old; check(not errs, "no errors " + str(errs[:2]))
    n = ctx.new_page(); n.add_init_script("navigator.requestMIDIAccess=async()=>{if(!window.yes)throw 1;return {inputs:new Map(),outputs:new Map()}}"); n.goto(URL.replace("index", "ipad")); n.wait_for_function("()=>/didn't allow/.test(document.getElementById('heard').textContent)", timeout=30000)
    n.evaluate("()=>{window.yes=1}"); n.mouse.click(300, 300); n.wait_for_timeout(500); check("No grid" in n.inner_text("#heard"), "ipad.html: a tap asks for MIDI again"); n.close()
    # no Web MIDI
    q = b.new_page(); q.add_init_script("delete Navigator.prototype.requestMIDIAccess"); q.goto(URL); q.wait_for_function("()=>!document.getElementById('real').disabled", timeout=30000); q.click("#real"); check("MIDIWeb" in q.inner_text("#said"), "says which app to use when there's no MIDI")
    # offline
    ipad.reload(); ipad.wait_for_function("()=>navigator.serviceWorker.controller", timeout=10000); ipad.wait_for_timeout(1500)
    s.shutdown(); s.server_close(); ctx.set_offline(True)
    ipad.goto(URL + "#grid"); ipad.reload(); ipad.wait_for_function("()=>!document.getElementById('real').disabled", timeout=40000)
    check(ipad.is_visible("#wire"), "opens without internet, straight into the real grid")
    t0 = time.time(); app.goto(URL.replace("index", "ipad")); app.wait_for_function("()=>document.getElementById('port').value=='g'", timeout=40000)
    check(True, "ipad.html opens without internet, in %.1f s" % (time.time() - t0))
    b.close()
print(len(bad), "failed"); sys.exit(bool(bad))
