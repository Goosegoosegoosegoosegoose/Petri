const L = (...a) => console.log(...a);
export default async (Grid) => {
  let g = new Grid(); g.run(4000);
  for (const t of [1, 2, 3, 4, 5, 6, 7, 8]) g.ask(`for s=0,15 do for d=0,7 do set_note(${t},s,5+d*2,1,100) end end`, 900);
  const n = 'local n=0 for t=1,8 do for _ in pairs(tracks[t].notes) do n=n+1 end end print(n, PAGES.tax~=nil, math.floor(collectgarbage("count")))';
  L('notes', g.ask(n, 200)); L('save', g.ask('save()', 2500));
  for (let i = 0; i < 3; i++) { g = new Grid(g.mcu.flash); g.run(1800); }
  g = new Grid(g.mcu.flash); g.run(4000); L('after 3 quick replugs:', JSON.stringify(g.text), g.ask(n, 200));
  g.midi.length = 0; g.frames.length = 0; g.ask('start(false)', 4000); const c = g.midi.filter(m => m.b[0] === 0xF8).map(m => m.t), d = c.slice(1).map((t, i) => t - c[i]);
  const on = g.midi.filter(m => (m.b[0] & 0xf0) === 0x90 && m.b[2]).length;
  L('1024 notes, 8 tracks: notes', on, 'in', ((c.at(-1) - c[0]) / 1000).toFixed(2), 's (want ~' + Math.round((c.at(-1) - c[0]) / 125) * 64 + ') clock max', Math.max(...d).toFixed(1), 'late', (c.at(-1) - c[0] - d.length * 20.8333).toFixed(1), g.ask(n, 200));
  // press keys while playing
  for (let x = 0; x < 8; x++) g.tap(x * 2, x % 6, 40); L('still fine', g.ask(n, 200)); L(JSON.stringify(g.text.slice(-200)));
}
