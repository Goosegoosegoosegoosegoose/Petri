"""tulip_picture.py: makes a picture for the Tulip's 256 colors (RGB332).

It mixes the Tulip's colors in a fine pattern so they look like the real ones.
    python3 tools/tulip_picture.py in.png out.png [preview.png]
Needs: pip install pillow numpy
"""
import sys
import numpy as np
from PIL import Image

im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
h, w = im.shape[:2]
bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
t = (np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w] + 0.5) / 16
t = np.where(im.max(axis=2) < 90, 0.5, t)[..., None]     # dark lines and text: no pattern
steps = np.array([7, 7, 3])
level = np.clip(np.floor(im * steps / 255 + t), 0, steps).astype(int)
r, g, b = level[..., 0], level[..., 1], level[..., 2]
index = (r << 5 | g << 2 | b).astype("uint8")
pal = []
for i in range(256):                # the middle of each step, so nothing rounds the wrong way
    pal += [(i >> 5) * 32 + 16, (i >> 2 & 7) * 32 + 16, (i & 3) * 64 + 32]
out = Image.fromarray(index, "P")
out.putpalette(pal)
out.save(sys.argv[2], optimize=True)
if len(sys.argv) > 3:               # how the Tulip's screen shows it
    Image.fromarray((level * 255 / steps).astype("uint8")).save(sys.argv[3])
