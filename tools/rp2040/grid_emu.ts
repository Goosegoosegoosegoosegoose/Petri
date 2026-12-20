// grid_emu.ts: runs the grid's firmware file (.uf2) on an emulated RP2040, with
// made-up keys, LEDs, flash chip, USB serial and USB MIDI, and a model of the
// 16 KB flash cache so that times are roughly right.
//   put this file in a clone of github.com/wokwi/rp2040js as demo/grid_emu.ts
//   npx tsx demo/grid_emu.ts FIRMWARE.uf2 SYMBOLS SCENARIO.mjs
// SYMBOLS: the output of arm-none-eabi-nm -C on the same build's .elf
import fs from 'fs';
import { pathToFileURL } from 'url';
import { Simulator } from '../src/simulator.js';
import { USBCDC } from '../src/usb/cdc.js';
import { ConsoleLogger, LogLevel } from '../src/utils/logging.js';
import { bootromB1 } from './bootrom.js';
import { loadUF2 } from './load-flash.js';

const [uf2, symfile, scenario] = process.argv.slice(2);
const sym: Record<string, number> = {};
for (const l of fs.readFileSync(symfile, 'utf8').split('\n')) {
  const m = l.match(/^(\w+) \w (.*)$/); if (m) sym[m[2]] = parseInt(m[1], 16);
}
const FLASH = 0x10000000, RAM = 0x20000000, MISS = 60;

export class Grid {
  sim = new Simulator(); mcu = this.sim.rp2040; clock = this.sim.clock; cdc: USBCDC;
  text = ''; midi: { t: number, b: number[] }[] = []; led = new Uint8Array(128 * 3); keys = new Uint8Array(16).fill(255);
  misses = 0; cycles = 0; hooks = new Map<number, () => void>(); frames: number[] = []; tags = new Int32Array(2048).fill(-1); lru = new Uint8Array(1024);
  constructor(flash?: Uint8Array) {
    const { mcu } = this;
    mcu.loadBootrom(bootromB1); mcu.logger = new ConsoleLogger(LogLevel.Error);
    if (flash) mcu.flash.set(flash); else mcu.flash.fill(255);
    loadUF2(uf2, mcu);
    const touch = (a: number) => {
      const line = (a - FLASH) >>> 3, set = line & 1023, i = set * 2;
      if (this.tags[i] === line) { this.lru[set] = 1; return; }
      if (this.tags[i + 1] === line) { this.lru[set] = 0; return; }
      const w = this.lru[set]; this.tags[i + w] = line; this.lru[set] = w ^ 1; this.misses++; this.extra += MISS;
    };
    for (const f of ['readUint32', 'readUint16', 'readUint8'] as const) {
      const old = mcu[f].bind(mcu);
      (mcu as any)[f] = (a: number) => { if (a >= FLASH && a < 0x11000000) touch(a); return old(a); };
    }
    const r = () => mcu.core.registers;
    const ret = () => { mcu.core.PC = r()[14] & ~1; };
    const hook = (n: string, f: () => void) => { if (!sym[n]) throw Error('no ' + n); this.hooks.set(sym[n] & ~1, f); };
    const clear = () => this.tags.fill(-1);
    hook('flash_range_erase', () => { const o = r()[0]; mcu.flash.fill(255, o, o + r()[1]); clear(); this.extra += (r()[1] >> 12) * 45000 * 125; ret(); });
    hook('flash_range_program', () => { const [o, p, n] = r(); for (let i = 0; i < n; i++) mcu.flash[o + i] &= mcu.readUint8(p + i); clear(); this.extra += (n >> 8) * 400 * 125; ret(); });
    hook('multicore_launch_core1', ret); hook('multicore_fifo_pop_blocking', ret);
    hook('multicore_lockout_start_blocking', ret); hook('multicore_lockout_end_blocking', ret);
    const rgb = Object.keys(sym).find((n) => n.startsWith('FreePoetTrellis::setGridRgb'));
    if (rgb) this.hooks.set(sym[rgb] & ~1, () => {
      const [, x, y, red] = r(), sp = mcu.core.SP, i = (y * 16 + x) * 3;
      if (x < 16 && y < 8) { this.led[i] = red; this.led[i + 1] = mcu.readUint8(sp); this.led[i + 2] = mcu.readUint8(sp + 4); }
    });
    hook('FreePoetTrellis::refresh()', () => { this.frames.push(this.ms); });
    let n = 0; const latch = mcu.gpio[17];
    latch.addListener((s: number) => { if (s === 1) n = 0; });
    mcu.spi[0].onTransmit = () => mcu.spi[0].completeTransmit(this.keys[n++ & 15]);
    // the LED strip's DMA never finishes here (no PIO clock), so it always reads as done
    const dma = mcu.dma as any, dr = dma.readUint32.bind(dma);
    dma.readUint32 = (o: number) => { const v = dr(o); return o < 0x300 && [0x0c, 0x10, 0x24, 0x30].includes(o & 0x3f) ? (v & ~(1 << 24)) >>> 0 : v; };
    for (const p of mcu.pio as any[]) { const pr = p.readUint32.bind(p); p.readUint32 = (o: number) => o === 4 ? (pr(o) | 0x0f000000) >>> 0 : pr(o); }
    this.cdc = new USBCDC(mcu.usbCtrl);
    this.cdc.onSerialData = (v) => { for (const b of v) this.text += String.fromCharCode(b); };
    const w = mcu.usbCtrl.onEndpointWrite!;
    mcu.usbCtrl.onEndpointWrite = (ep, buf) => {
      if (ep === 5) for (let i = 0; i + 3 < buf.length; i += 4) this.midi.push({ t: this.ms, b: [...buf.slice(i + 1, i + 4)] });
      w(ep, buf);
    };
    mcu.core.PC = 0x10000000;
  }
  extra = 0;
  get ms() { return this.clock.nanos / 1e6; }
  run(ms: number) {
    const { mcu, clock, hooks } = this, end = clock.nanos + ms * 1e6, core = mcu.core;
    while (clock.nanos < end) {
      if (core.waiting) {
        const next = clock.nanosToNextAlarm;
        clock.tick(Math.min(next > 0 ? next : 1000, end - clock.nanos));
        if (core.interruptsUpdated && core.checkForInterrupts()) core.waiting = false;
        continue;
      }
      const h = hooks.get(core.PC); if (h) h();
      const c = core.executeInstruction() + this.extra; this.extra = 0; this.cycles += c;
      clock.tick(c * 8);
    }
  }
  key(x: number, y: number, down: boolean) { const k = x * 8 + y, b = 1 << (k & 7); if (down) this.keys[k >> 3] &= ~b; else this.keys[k >> 3] |= b; }
  tap(x: number, y: number, ms = 60) { this.key(x, y, true); this.run(ms); this.key(x, y, false); this.run(ms); }
  send(s: string) { for (const c of s) { this.cdc.sendSerialByte(c.charCodeAt(0)); } }
  ask(s: string, ms = 60) { const n = this.text.length; this.send(s + '\n'); this.run(ms); return this.text.slice(n).trim(); }
  picture() { let o = ''; for (let y = 0; y < 8; y++) { for (let x = 0; x < 16; x++) { const i = (y * 16 + x) * 3; o += [0, 1, 2].map((k) => (this.led[i + k] >> 4).toString(16)).join('') + ' '; } o += '\n'; } return o; }
}
if (scenario) await (await import(pathToFileURL(scenario).href)).default(Grid, sym);
process.exit(0);   // the emulated PIO would keep the program alive
