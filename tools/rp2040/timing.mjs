import fs from 'fs';
const L = (...a) => console.log(...a);
export default async (Grid, sym) => {
  const old = process.env.OLD; let g = new Grid(); g.run(1500);
  if (old) {
    g = new Grid(fs.readFileSync('/tmp/oldflash.bin')); g.run(5000); L(JSON.stringify(g.text.slice(-400)));
  } else g.run(1500);
  let f8 = []; const tick = async (name, ms) => { g.midi.length = 0; const f0 = g.frames.length; g.run(ms);
    const c = g.midi.filter(m => m.b[0] === 0xF8).map(m => m.t), d = c.slice(1).map((t, i) => t - c[i]).sort((a, b) => a - b);
    const on = g.midi.filter(m => (m.b[0] & 0xf0) === 0x90 && m.b[2]).length;
    L(name.padEnd(22), 'notes', on, '| clock', d.length, 'want 20.83: min', d[0]?.toFixed(1), 'p90', d[Math.floor(d.length * .9)]?.toFixed(1), 'max', d.at(-1)?.toFixed(1), '| late total', (c.at(-1) - c[0] - d.length * 20.8333).toFixed(1), '| frames/s', ((g.frames.length - f0) * 1000 / ms).toFixed(0)); };
  const notes = (ts) => { for (const t of ts) g.ask(`for s=0,15 do for d=0,2 do set_note(${t},s,10+d*2,1,100) end end`, 700); };
  g.ask('CLOCK_OUT=true', 50);
  g.ask('for k=1,2 do cur=k; set_engine("eu") end cur=3; set_engine(nil)', 400); notes([3, 4, 5]);
  L('mem', g.ask('collectgarbage() print(collectgarbage("count"))', 200));
  g.ask('start(false)', 300); await tick('2 euclid + 3 tracks', 3000);
  if (!old) {
    notes([6]); g.ask('for k=1,3 do cur=k; set_engine("tax") end cur=1', 500);
    for (const p of ['tax', 'eu']) { g.ask(`cur=${p == 'tax' ? 1 : 4}; set_engine("${p}"); gen_open("${p}")`, 300); await tick('all, page ' + p, 3000); }
    notes([7, 8]); await tick('more notes', 2000);
  }
  g.key(9, 2, true); await tick('key held', 600); g.key(9, 2, false); g.run(200);
  L('mem', g.ask('print(collectgarbage("count"))', 100)); g.ask('stop()', 1500); L('text', JSON.stringify(g.text.slice(-300)));
  if (!old) { g.ask('save()', 1500); L(g.ask('for _,f in ipairs(fs_list_files()) do print(f.name or f) end', 100));
    const n = 'local n=0 for t=1,8 do for _ in pairs(tracks[t].notes) do n=n+1 end end print(n, PAGES.tax~=nil)'; L('notes before', g.ask(n, 100));
    g = new Grid(g.mcu.flash); g.run(3000); L('power cycle:', JSON.stringify(g.text)); L('notes after', g.ask(n, 100)); L(g.picture()); }
}
