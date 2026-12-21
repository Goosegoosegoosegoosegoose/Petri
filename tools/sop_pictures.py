"""Takes the pictures for the SOP from the browser version: the Companion App's screen and the
grid, drawn in the SOP's hand-drawn Greek style (greek.py)."""
import sys; sys.path.insert(0, "/home/claude/petri/tools")
import http.server, threading, functools, io
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8124),functools.partial(H,directory='/home/claude/petri/web')); threading.Thread(target=s.serve_forever,daemon=True).start()
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
import os, sys; OUT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/sop_pics')+'/'; os.makedirs(OUT,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':1100,'height':1500},device_scale_factor=1.25)
    pg.goto('http://127.0.0.1:8124/index.html'); pg.wait_for_timeout(5000)
    def pad(x,y,n=1):
        for _ in range(n): pg.click(f'.pad[data-x="{x}"][data-y="{y}"]'); pg.wait_for_timeout(120)
    def im(sel): 
        pg.mouse.move(5,5); return Image.open(io.BytesIO(pg.locator(sel).screenshot())).convert('RGB')
    import greek
    def shot(name,rows,tulip=True,wait=900):
        pg.wait_for_timeout(wait)
        pads=pg.evaluate("""()=>{const out=[];for(let y=1;y<=8;y++){const r=[];for(let x=1;x<=16;x++){
          const el=document.querySelector(`.pad[data-x="${x}"][data-y="${y}"]`);const m=(el.style.background||'').match(/rgb\\((\\d+), (\\d+), (\\d+)\\)/);
          const b=el.querySelector('b'); const lab=b?b.textContent.trim():'';
          r.push(m?[+m[1],+m[2],+m[3],lab]:(lab?[23,22,21,lab]:null));}out.push(r);}return out;}""")
        t=im('#screen') if tulip else None
        print(name, greek.render(pads,t,rows,OUT+name+'.png'))
    ev=lambda lua:pg.evaluate('s=>{const {lua,lauxlib,to_luastring}=fengari;if(lauxlib.luaL_dostring(fengari.L,to_luastring(s)))throw Error(fengari.to_jsstring(lua.lua_tostring(fengari.L,-1)))}',lua)
    BOT=(8,8,'Row 8: tracks,\npages, arrows'); TAB=(7,7,'Row 7\ntabs, tools')
    # a small tune on the piano roll
    ev("set_bpm(112,true); for _,n in ipairs{{0,14,4},{4,16,2},{6,18,2},{8,17,4},{12,16,2},{14,15,2}} do set_note(1,n[1],n[2],n[3],100) end draw()")
    shot('01_roll',[(1,7,'Rows 1–7\nnotes\n(high at top,\nleft to right\n= time)'),BOT],wait=1500)
    pad(9,8); shot('02_set',[(1,1,'Scale'),(2,3,'Root note'),(4,4,'Zoom, length'),(5,5,'Octave,\ntempo'),(6,6,'Copy, undo,\nclear'),(7,7,'Mutes,\nengine'),BOT]); pad(9,8)
    for t,l in ((2,16),(3,32),(7,16)): ev(f"tracks[{t}].len={l}; for s=0,{l}-1,{t+1} do set_note({t},s,14+s%5,1,100) end")
    ev("for s=0,15,4 do set_note(6,s,14,1,100) end draw()")
    pad(1,8); shot('03_overview',[(1,8,'One row\nper track.\nTrack 8 on\ntop, track 1\nat the\nbottom.\nTap to jump\nthere')]); pad(1,8)
    pg.click('#empty'); pg.wait_for_timeout(300)
    pad(10,8); pad(5,4); shot('04_euc',[(1,2,'Steps'),(3,3,'Steps: 16'),(4,4,'Pulses: 5'),(5,5,'Rotate: 0'),(6,6,'Division: 1/16'),TAB,BOT],wait=1500)
    pad(4,7); pad(3,5); pad(5,5); shot('05_pitch',[(1,2,'Steps'),(3,6,'The notes\nit may use.\nEach row\nstarts on\nthe root,\nan octave up'),TAB,BOT])
    # AUTO: lane A turns the pattern
    pad(1,7); pad(3,4); pad(8,7); pad(8,7); pad(1,3); pad(3,4); pad(4,5); pad(15,6)
    pad(16,8); pg.wait_for_timeout(5200)
    shot('12_auto',[(1,2,'The steps,\nturning'),(3,3,'What: rotate'),(4,4,'Shape:\nramp up'),(5,5,'Rate: 4 bars'),(6,6,'Depth: +7'),TAB,BOT],wait=200)
    pad(16,8); pg.wait_for_timeout(300)
    # Track MIDI
    pg.evaluate("""()=>{const R=window.petriRoutes, mk=n=>({name:n,state:'connected',send(){}});
      R.wire.midi={outputs:new Map([['a',mk('MIDI interface 1')],['b',mk('MIDI interface 2')],['c',mk('USB synth')]]),inputs:new Map()};
      const set=[['MIDI interface 1',1],['MIDI interface 1',2],['MIDI interface 2',1],['USB synth',1],['sound',5],['MIDI interface 2',10],['MIDI interface 2',3],['off',8]];
      set.forEach(([to,ch],i)=>{R.routes[i].to=to;R.routes[i].ch=ch;});}""")
    pg.click('.top .routebtn'); pg.wait_for_timeout(500)
    greek.render_panel(Image.open(io.BytesIO(pg.locator('#routes').screenshot())).convert('RGB'), OUT+'14_trackmidi.png', 'COMPANION APP \u00b7 TRACK MIDI')
    pg.click('#routedone'); pg.wait_for_timeout(200)
    greek.render_xl(OUT+'15_xl.png')
    # the demo for Taxis
    pg.click('#go'); pg.wait_for_timeout(400); pg.click('#go'); pg.wait_for_timeout(300)
    pad(1,8); pg.wait_for_timeout(300)
    if pg.evaluate('()=>0')==0: pass
    shot('06_chord',[(1,1,'Chords'),(3,3,'Root'),(4,4,'Type'),(5,5,'Inversion'),(6,6,'Length'),TAB,BOT],wait=1500)
    pad(6,8); shot('07_multi',[(1,1,'Lane 6  F'),(2,2,'Lane 5  E'),(3,3,'Lane 4  D'),(4,4,'Lane 3  C'),(5,5,'Lane 2  B'),(6,6,'Lane 1  A'),TAB,BOT],wait=1500)
    pad(3,8); pad(11,7); shot('08_stoch',[(1,1,'The loop'),(3,6,'How often\neach note\ncomes up'),TAB,BOT],wait=1500)
    pad(4,8); 
    if not pg.evaluate("()=>document.querySelector('.pad[data-x=\"1\"][data-y=\"7\"] b').textContent"): pad(11,8)
    pad(5,7); [pad(x,6) for x in (1,4,7,11,13)]; pad(2,1); pad(11,7); pad(4,1); pad(11,7); pad(2,1)
    shot('09_matrix',[(1,1,'Pick a lane'),(2,6,'Its 16\nvalues'),TAB,BOT],wait=1800)
    pad(7,8); pg.wait_for_timeout(200)
    if not pg.evaluate("()=>document.querySelector('.pad[data-x=\"1\"][data-y=\"7\"] b').textContent"): pad(11,8)
    pad(1,7); pad(13,1); pad(3,4); pad(4,5); shot('10_trigs',[(1,2,'Biblion\'s\nsteps'),(3,3,'Chance'),(4,4,'Repeats'),(5,5,'When'),(6,6,'Velocity'),TAB,BOT],wait=1500)
    pad(8,7); 
    for x in (1,2,3): pad(x,4)
    for i,(a,n) in enumerate(((1,4),(2,2),(1,8),(3,4))): pad(i+1,1); pad(a,5); pad(n,6)
    pad(1,2); shot('11_song',[(1,1,'Song slots'),(2,2,'Song on / off'),(3,3,'Load'),(4,4,'Save'),(5,5,"Slot's pattern"),(6,6,"Slot's bars"),TAB,BOT],wait=1500)
    pg.click('#empty'); pg.wait_for_timeout(300)
    pg.click('#duet'); pg.wait_for_timeout(2500)
    def hold(x,y,ms):
        bb=pg.locator(f'.pad[data-x="{x}"][data-y="{y}"]').bounding_box(); pg.mouse.move(bb['x']+20,bb['y']+20); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up(); pg.wait_for_timeout(60)
    for x,y in ((1,5),(3,5),(5,5),(4,5),(3,5)): hold(x,y,260)
    pg.wait_for_function("()=>{const {lua,lauxlib,to_luastring}=fengari,L=fengari.L;return getComputedStyle(document.querySelector('.pad[data-x=\"2\"][data-y=\"1\"]')).backgroundColor.match(/\\d+/g)[0]>120}",timeout=9000)
    shot('13_response',[(1,1,'Whose turn'),(2,6,'Keyboard:\nplay here'),(7,7,'Row 7\ntabs, tools'),BOT],wait=1300)
    b.close()
