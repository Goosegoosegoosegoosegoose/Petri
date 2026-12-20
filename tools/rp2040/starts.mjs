import fs from 'fs';
const L = (...a) => console.log(...a);
export default async (Grid) => {
  let g = new Grid(fs.readFileSync('/tmp/oldflash.bin')); g.run(4500); L('1 over the old files:', JSON.stringify(g.text), g.picture().split('\n')[7]);
  g = new Grid(g.mcu.flash); g.run(3000); L('2 second start:', JSON.stringify(g.text));
  g.ask('fs_write_file("hello.lua", "print(\\"hello script\\") grid_led_all(5) grid_refresh()")', 400); g.ask('first("hello.lua")', 400);
  g = new Grid(g.mcu.flash); g.run(3000); L('3 another script first:', JSON.stringify(g.text), g.ask('print(collectgarbage("count"))', 100));
  g.ask('first("petri.lua")', 400); g = new Grid(g.mcu.flash); g.run(3000); L('4 back to petri:', JSON.stringify(g.text));
  g.ask('first()', 400); g = new Grid(g.mcu.flash); g.run(3000); L('5 first() emptied:', JSON.stringify(g.text));
  g.ask('fs_write_file("my_conf.lua", "PARTS.taxis=false BPM=99")', 400); g = new Grid(g.mcu.flash); g.run(3000); L('6 my_conf:', JSON.stringify(g.text), g.ask('print(PAGES.tax==nil)', 100));
  g.ask('fs_write_file("my_conf.lua", "PARTS.taxis=(")', 400); g = new Grid(g.mcu.flash); g.run(3000); L('7 broken my_conf:', JSON.stringify(g.text)); g.ask('fs_remove_file("my_conf.lua")', 300);
  const f = g.mcu.flash.slice();
  for (const ms of [2000, 4000]) { g = new Grid(f.slice()); g.key(0, 0, true); g.run(ms); g.key(0, 0, false); g.run(3000); L('8 top-left held', ms, JSON.stringify(g.text), 'mode byte', g.mcu.flash[0x100001]); }
  g = new Grid(f.slice()); for (let i = 0; i < 3; i++) { g.run(1800); g = new Grid(g.mcu.flash); } g.run(3000); L('9 after three cut-off starts:', JSON.stringify(g.text), g.ask('print(PAGES.eu~=nil,PAGES.tax~=nil)', 100));
}
