import cv2
import numpy as np

tr3 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr3.png")
# tr3 is 110x110. Right edge is x=110, top edge is y=0.
# Background is blue gradient.
# Star is bright cyan/white pixels.
# Let's inspect where the star pixels are:
# Star brightness is much higher in blue and green channels:
star_mask = (tr3[:, :, 0] > 230) & (tr3[:, :, 1] > 180)
ys, xs = np.where(star_mask)
print(f"Star mask in 110x110: x from {xs.min()} to {xs.max()}, y from {ys.min()} to {ys.max()}")

# Let's find the centers of the two stars:
# Look at contours of star_mask
star_mask_uint8 = (star_mask * 255).astype(np.uint8)
contours, _ = cv2.findContours(star_mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print("Found star contours:", len(contours))
for c in contours:
    x, y, w, h = cv2.boundingRect(c)
    print(f"Star bbox: x={x}, y={y}, w={w}, h={h}")
