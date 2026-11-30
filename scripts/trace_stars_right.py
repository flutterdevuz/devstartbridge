from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)
c3 = arr[0:205, 700:1019]
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

# Watermark in Card 3 right side: x > 220 in c3
diff_r = c3[:, 220:, 0] - np.linspace(76, 12, 205)[:, None]
star_mask = diff_r > 15

for y in range(0, 100, 4):
    cols = np.where(star_mask[y, :])[0]
    if len(cols) > 0:
        c_min = (cols.min() + 220) * scale_x
        c_max = (cols.max() + 220) * scale_x
        print(f"y={y*scale_y:.1f}: x=[{c_min:.1f}, {c_max:.1f}]")
