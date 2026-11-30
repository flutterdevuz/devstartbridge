from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)

# Card 1: x in [26, 344] -> right half x in [200, 319] of c1 (which is x in [226, 345] of img)
c1 = arr[0:205, 26:345]
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

# Watermark in Card 1 right half
# Let's inspect x in [200, 318], y in [0, 204]
wm1_mask = (c1[:, 200:, 0] < 210) & (c1[:, 200:, 1] < 240) & (c1[:, 200:, 2] > 240)
rows, cols = np.where(wm1_mask)
print(f"Card 1 WM in c1 (x offset 200): x=[{(cols.min()+200)*scale_x:.1f}, {(cols.max()+200)*scale_x:.1f}], y=[{rows.min()*scale_y:.1f}, {rows.max()*scale_y:.1f}]")

# Let's find circle head center in Card 1:
# The head is between y=10 and y=80 in c1
head_m = wm1_mask[10:80, :]
h_r, h_c = np.where(head_m)
if len(h_r) > 0:
    min_x = (h_c.min() + 200) * scale_x
    max_x = (h_c.max() + 200) * scale_x
    min_y = (h_r.min() + 10) * scale_y
    max_y = (h_r.max() + 10) * scale_y
    print(f"Head: x=[{min_x:.1f}, {max_x:.1f}], y=[{min_y:.1f}, {max_y:.1f}], cx={(min_x+max_x)/2:.1f}, cy={(min_y+max_y)/2:.1f}, r={(max_x-min_x)/2:.1f}")

# Card 2 Pencil in right half:
c2 = arr[0:205, 362:683]
wm2_mask = (c2[:, 180:, 0] < 210) & (c2[:, 180:, 1] < 240) & (c2[:, 180:, 2] > 240)
r2, c2_cols = np.where(wm2_mask)
if len(r2) > 0:
    min_x = (c2_cols.min() + 180) * scale_x
    max_x = (c2_cols.max() + 180) * scale_x
    min_y = r2.min() * scale_y
    max_y = r2.max() * scale_y
    print(f"Pencil in c2: x=[{min_x:.1f}, {max_x:.1f}], y=[{min_y:.1f}, {max_y:.1f}]")

# Card 3 Stars in right half:
c3 = arr[0:205, 700:1019]
# Star color is lighter blue/white compared to gradient
# Background gradient is:
# row 0: [76, 166, 236]
# row 204: [12, 132, 208]
# Star is where R > background_R + 15
diff3 = c3[:, 160:, 0] - np.linspace(76, 12, 205)[:, None]
wm3_mask = diff3 > 15
r3, c3_cols = np.where(wm3_mask)
if len(r3) > 0:
    min_x = (c3_cols.min() + 160) * scale_x
    max_x = (c3_cols.max() + 160) * scale_x
    min_y = r3.min() * scale_y
    max_y = r3.max() * scale_y
    print(f"Stars in c3: x=[{min_x:.1f}, {max_x:.1f}], y=[{min_y:.1f}, {max_y:.1f}]")
