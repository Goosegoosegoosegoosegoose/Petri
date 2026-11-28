# petri_splash.py: shows the Petri splash screen on Tulip
# Copy petri_splash.py and petri_splash.png into your Tulip user folder.
# Run once:      run('petri_splash')   or   import petri_splash
# Run at boot:   edit('boot.py') and add the line:  import petri_splash

import tulip

tulip.bg_clear()
tulip.bg_png('petri_splash.png', 0, 0)
