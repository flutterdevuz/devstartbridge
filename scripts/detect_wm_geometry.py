from PIL import Image
import numpy as np

# Let's inspect c1_wm: Card 1 starts at x=26 in img, ends at 344 (width 318)
# Scaled to 361.75 x 215
scale_x = 361.75 / 319.0
scale_y = 215.0 / 205.0

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)

# Card 1: x in [26, 344], y in [0, 204]
# Watermark color is #bde4fc -> rgb(189, 228, 252)
# Card background is #ebf6fe -> rgb(235, 246, 254)
# Let's find mask of watermark in Card 1
c1 = arr[0:205, 26:345]
bg1 = np.array([235, 246, 254])
# Watermark is darker blue (lower R and lower G)
wm1_mask = (c1[:, :, 0] < 210) & (c1[:, :, 1] < 240) & (c1[:, :, 2] > 240)

# Find circle head in c1
# Find bounding box of head
# In c1, head is near the top right
head_rows, head_cols = np.where(wm1_mask[:100, :])
if len(head_rows) > 0:
    min_y, max_y = head_rows.min(), head_rows.max()
    min_x, max_x = head_cols.min(), head_cols.max()
    print(f"Card 1 Head in c1: x=[{min_x}, {max_x}], y=[{min_y}, {max_y}]")
    print(f"Scaled to 362x215: x=[{min_x*scale_x:.1f}, {max_x*scale_x:.1f}], y=[{min_y*scale_y:.1f}, {max_y*scale_y:.1f}]")
    print(f"Center: cx={(min_x+max_x)/2*scale_x:.1f}, cy={(min_y+max_y)/2*scale_y:.1f}, r={(max_x-min_x)/2*scale_x:.1f}")

# Find shoulder in c1 (rows 70 to 204)
sh_rows, sh_cols = np.where(wm1_mask[70:, :])
if len(sh_rows) > 0:
    print(f"Card 1 Shoulder in c1: x=[{sh_cols.min()*scale_x:.1f}, {sh_cols.max()*scale_x:.1f}], y=[{(sh_rows.min()+70)*scale_y:.1f}, {(sh_rows.max()+70)*scale_y:.1f}]")

# Card 2: x in [362, 682], y in [0, 204]
c2 = arr[0:205, 362:683]
wm2_mask = (c2[:, :, 0] < 210) & (c2[:, :, 1] < 240) & (c2[:, :, 2] > 240)
wm2_rows, wm2_cols = np.where(wm2_mask)
if len(wm2_rows) > 0:
    print(f"Card 2 Pencil: x=[{wm2_cols.min()*scale_x:.1f}, {wm2_cols.max()*scale_x:.1f}], y=[{wm2_rows.min()*scale_y:.1f}, {wm2_rows.max()*scale_y:.1f}]")

# Card 3: x in [700, 1018], y in [0, 204]
# Watermark in card 3 is lighter/white stars on blue gradient
c3 = arr[0:205, 700:1019]
# Blue gradient: R is ~12..76, G is ~132..166, B is ~208..236
# Star is lighter (higher R, G, B)
# Let's find pixels where R > 100 or diff from gradient is positive
wm3_mask = (c3[:, :, 0] > 100) & (c3[:, :, 1] > 180)
wm3_rows, wm3_cols = np.where(wm3_mask)
if len(wm3_rows) > 0:
    print(f"Card 3 Stars: x=[{wm3_cols.min()*scale_x:.1f}, {wm3_cols.max()*scale_x:.1f}], y=[{wm3_rows.min()*scale_y:.1f}, {wm3_rows.max()*scale_y:.1f}]")
