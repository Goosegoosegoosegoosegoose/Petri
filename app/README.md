# Petri for iPad

An app and an AUv3 MIDI plugin. Both show `web/ipad.html` from inside the app, so
nothing needs the internet. The grid still runs Petri itself; this is its screen.

- `Shared/PetriView.m`: the page, and Web MIDI for it.
- `Petri/main.m`: the app. Talks to the MIDI devices plugged into the iPad.
- `PetriAU/PetriAU.m`: the plugin. In the host, send the grid to Petri, Petri's
  output "Notes" to the synths, and its output "Grid" back to the grid.
- `Tests/`: run on a simulated iPad with a recording of the grid.
- `build.sh`: run by GitHub (`.github/workflows/app.yml`). Results and `Petri.ipa`
  are on the branch `app-build`.

`Petri.ipa` isn't signed with an account. Install it with a tool that signs it
(Sideloadly, PlumeImpactor: 7 days with a free Apple account) or on a jailbroken iPad.
