# Petri iPad: jailbreak and install guide (Dec 20, 2026)

For the spare **iPad 6th gen** (MR7F2LL/A, A10, 32 GB) on **iPadOS 17.7.11** (its last version).
Source: https://ios.cfw.guide/installing-dopamine (supports A13 and earlier on iPadOS 17.4 to 18.7.1).
Only use the links below; many look-alike jailbreak sites are fake. Jailbreaking can cause crashes or data loss: only on the spare iPad.

## Before you start
1. Copy off anything you want to keep. Charge it past 50%.
2. Was the screen ever replaced? If yes, stop and ask first.
3. Make a spare Apple account for this. Never type passwords into chat.

## On the PC
4. iTunes from Apple (not the Microsoft Store): https://www.apple.com/itunes/download/win64
5. Impactor (was PlumeImpactor; project archived Dec 4, 2026, still works). 64-bit Windows:
   https://github.com/claration/impactor/releases/download/v2.7.3/Impactor-windows-x86_64-setup.exe
   If it fails to sign in: use Sideloadly (sideloadly.io) instead.
6. Dopamine.ipa (not .tipa): https://ellekit.space/dopamine/
   **Windows Security deletes it** (it's an exploit, so it's flagged as a hacking tool). Fix:
   make a folder like `Documents\jailbreak`, then Windows Security > Virus & threat protection >
   Manage settings > Exclusions > Add an exclusion > Folder > that folder. Download into it
   (in the browser's download list choose Keep). Exclude only that folder; remove it after.

## Put Dopamine on the iPad
7. Plug the iPad into the PC, tap **Trust** on the iPad.
8. Impactor: Settings > Sign In with the spare account, close Settings, drag in Dopamine.ipa, click **Install**.

## On the iPad (Wi-Fi on)
9. Settings > General > Device Management (or VPN & Device Management) > your account > **Trust**.
10. Settings > Privacy & Security > **Developer Mode** (at the bottom) > on, let it restart.
11. Open Dopamine right away, tap **Jailbreak**. If it asks to respring or crashes, let it, then tap Jailbreak again.
12. Done when **Sileo** appears. In Sileo: Sources > ElleKit > Get; Search PreferenceLoader > Get;
    Queued > Confirm > Reboot Device (stays jailbroken). Install nothing else yet.

## The 7-day limit
Dopamine must be re-signed every 7 days (redo step 8). The jailbreak keeps working while the iPad
stays on; after a full restart past 7 days, redo 7-8, then 11. Keep it on and charged.

## Installing Petri
- File: `Petri.ipa` (in `Documents\iii`; newest build always on GitHub branch `app-build`).
- Same way as Dopamine: Impactor, drag in Petri.ipa, Install (steps 9-10 only once).
  Signed this way it also lasts 7 days. A permanent install on the jailbroken iPad is still to be worked out.
- Grid needs Apple's **Lightning to USB 3 Camera Adapter** (has a charging port).
- As an app: the bottom line should say "Hearing iii".
- In AUM: add Petri as a MIDI plugin. Grid → Petri; Petri "Notes" → synths; Petri "Grid" → back to the grid.
