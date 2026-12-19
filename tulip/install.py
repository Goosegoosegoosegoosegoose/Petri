# install.py - puts Petri on the Tulip (needs Wi-Fi). Run it again to update.
#
#   tulip.wifi('name', 'password')
#   u = 'https://raw.githubusercontent.com/Goosegoosegoosegoosegoose/Petri/pages/tulip/'
#   tulip.url_save(u + 'install.py', 'install.py')
#   execfile('install.py')

import os, sys, tulip

# 'pages' is the new version (EUC, Taxis, Launch Control XL 3). 'main' after it's merged
BRANCH = 'pages'
URL = 'https://raw.githubusercontent.com/Goosegoosegoosegoosegoose/Petri/' + BRANCH + '/tulip/petri/'
FOLDER = tulip.root_dir() + 'user/petri'

if not tulip.exists(FOLDER):
    os.mkdir(FOLDER)
for f in ('petri_splash.png', 'petri_cv.py', 'petri_draw.py', 'petri_knobs.py', 'petri_pages.py',
          'petri_euclid.py', 'petri_taxis.py', 'petri_xl.py', 'petri_answer.py', 'petri_response.py',
          'petri.py'):
    print('getting', f)
    tulip.url_save(URL + f, FOLDER + '/new.tmp')
    with open(FOLDER + '/new.tmp', 'rb') as new:
        start = new.read(100)
    if (b'PNG' if f.endswith('png') else f.encode()) not in start:   # an error page
        print("That didn't work, so the old", f, "is still there. Try again.")
        break
    if tulip.exists(FOLDER + '/' + f):
        os.remove(FOLDER + '/' + f)
    os.rename(FOLDER + '/new.tmp', FOLDER + '/' + f)
else:
    if 'petri_draw' in sys.modules:      # the old files are still in memory
        print("Now restart the Tulip:  import machine; machine.reset()")
    print("Done. Start it with:  run('petri')")
    print("To open it at power-up, while it's running:  import petri; petri.at_power_up()")
