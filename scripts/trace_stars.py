from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)
c3 = arr[0:205, 700:1019]
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

# In Card 3, the background is blue:
# row 0: R~76, G~166, B~236
# row 204: R~12, G~132, B~208
# Stars are translucent white overlay (R increases by 25-50, G increases by 20-40, B increases)
diff_r = c3[:, :, 0] - np.linspace(76, 12, 205)[:, None]
star_mask = diff_r > 18

for y in range(0, 120, 6):
    cols = np.where(star_mask[y, :])[0]
    if len(cols) > 0:
        print(f"y={y*scale_y:.1f}: x=[{cols.min()*scale_x:.1f}, {cols.max()*scale_x:.1f}] (count={len(cols)})")
