# Petri – Goals Cheat Sheet

## Decisions so far

- No host (Loopy Pro, Cubasis, Cubase, AUM) lets a controller read or edit the notes in its clips, so the note data must live in something we control.
- The grid connects to the iPad directly in iii mode as USB-MIDI; no norns needed. norns is still available in serial mode.
- Hapax is on hold: strong for MPE sequencing, but no audio and over $1,000. Loopy Pro 2.0 already does MIDI clips.

## Grid facts

- FREEPOET Grid 01: NeoTrellis-based, 8 × 16, RGB LEDs in hardware.
- Firmware 260114 adds custom key colors; 260512 adds iii.
- iii mode: hold the corner key nearest the USB-C port while plugging in. Plasma/wave animation = iii; particle animation = serial mode.
- Limits: stock iii has trouble with scripts over about 32 KB; the grid can't record MPE.

## Two-way grid ↔ iPad plan

- **iPad program (source of truth):** stores the notes, sends MIDI to synths and the host.
- **Grid (iii script):** draws the piano roll and transport, sends edits like "add note on track 2, step 5, pitch 60, length 2".
- **Both directions:** edits on either side go to the other; full pattern dump when the grid connects.
- **Host (Loopy Pro or Cubasis):** plays the output, audio loops and effects, shared clock.

Ways to build the iPad side:

1. **Mozaic (prototype):** scripted AUv3 MIDI plugin with tempo sync, state saving and SysEx in and out. No on-screen piano roll, so the grid is the main view.
2. **Swift Playgrounds app (full version):** built on the iPad, using the MIDIKit library. Real piano roll on screen. Standalone app, not a plugin.

Optional trick: the grid listens to a Loopy Pro clip for one loop and captures an editable copy (the copies won't stay linked).

## Build workflow with Claude

| Device | How we prototype |
|---|---|
| PC (grid iii scripts) | Claude writes `.lua` files into a connected folder; upload with diii (`u script.lua`). |
| iPad (Mozaic) | Claude and AUM/Loopy Pro side by side in Split View. Paste the script into Mozaic, Upload, paste back errors or `Log` output. |
| Tulip Web (browser on the PC) | Claude drives Tulip Web via Claude in Chrome or the desktop app's browser. AMY patches, sequencers, UIs and MIDI carry over; I2C CV and Wi-Fi need the real Tulip. |
| Tulip (hardware) | Paste code into its editor, fetch with `tulip.url_save(url, filename)`, or push over USB with `mpremote`. |

## Next steps

- [ ] Run the [[Grid Color Test]]
- [ ] Plug the grid into the iPad in iii mode; check it shows up as MIDI in AUM or Loopy Pro
- [ ] Pick the host: Loopy Pro or Cubasis
- [ ] Draft the two-way message protocol: note add/remove/move, full-pattern dump, transport, LED state
- [ ] Draft the grid key map: pitch rows, transport row, track colors or brightness
- [ ] Build the Mozaic + iii prototype, then decide on the Swift app
- [ ] [[Tulip CV Setup]] first test when parts arrive

Live version of this sheet (Claude Docs): https://claude.ai/artifact/8p7PDNwAmByDdiCKfvn52h
Mascot canvas: https://claude.ai/artifact/A8RSqR2Qjsv8GonPhpXXPe
