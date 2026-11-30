from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)

# Card 3 bounds in img: x in [700, 1018], y in [0, 204]
# Card 3 width = 319, height = 205
# Let's map pixel (x, y) in Card 3 to [0..361.75, 0..215]
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

c3 = arr[0:205, 700:1019]

# Find local maxima of brightness in c3 top-right (x > 200, y < 100)
sub = c3[:100, 200:]
bright = sub.mean(axis=2)

# Find coordinates of top brightest pixels
coords = np.argwhere(bright > 180)
# Convert to card coords
for y, x_rel in coords[::10]:
    x = x_rel + 200
    print(f"Bright pixel at Card 3: x={x*scale_x:.1f}, y={y*scale_y:.1f}, rgb={c3[y, x]}")
