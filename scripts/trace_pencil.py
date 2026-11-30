from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)
c2 = arr[0:205, 362:683]
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

# Watermark mask in c2
wm2_mask = (c2[:, :, 0] < 210) & (c2[:, :, 1] < 240) & (c2[:, :, 2] > 240)
# Let's print rows from top to bottom where pencil exists and its x extent
for y in range(0, 205, 10):
    cols = np.where(wm2_mask[y, :])[0]
    if len(cols) > 0:
        print(f"y={y*scale_y:.1f}: x=[{cols.min()*scale_x:.1f}, {cols.max()*scale_x:.1f}]")
