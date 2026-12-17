# install.py - puts Petri on the Tulip (needs Wi-Fi). Run it again to update.
#
#   tulip.wifi('name', 'password')
#   u = 'https://raw.githubusercontent.com/Goosegoosegoosegoosegoose/Petri/main/tulip/'
#   tulip.url_save(u + 'install.py', 'install.py')
#   execfile('install.py')

import os, tulip

URL = 'https://raw.githubusercontent.com/Goosegoosegoosegoosegoose/Petri/main/tulip/petri/'
FOLDER = tulip.root_dir() + 'user/petri'

if not tulip.exists(FOLDER):
    os.mkdir(FOLDER)
for f in ('petri_cv.py', 'petri_knobs.py', 'petri.py'):
    print('getting', f)
    tulip.url_save(URL + f, FOLDER + '/new.tmp')
    text = open(FOLDER + '/new.tmp').read()
    if f not in text[:100]:            # an error page, not the file
        print("That didn't work, so the old", f, "is still there. Try again.")
        break
    if tulip.exists(FOLDER + '/' + f):
        os.remove(FOLDER + '/' + f)
    os.rename(FOLDER + '/new.tmp', FOLDER + '/' + f)
else:
    print("Done. Start it with:  run('petri')")
