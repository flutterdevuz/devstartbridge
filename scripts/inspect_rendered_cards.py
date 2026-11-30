import cv2
import numpy as np

img = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\current_steps_section.png")
print("current_steps_section shape:", img.shape)

# Let's find card contours in current_steps_section
# In current_steps_section, background is white/light
# Cards have blue borders or light blue background
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# Detect light blue card regions
# Card 1 and 2: BGR ~ [254, 246, 235]
# Card 3: blue gradient
cards_mask = (img[:,:,0] > 200) & (img[:,:,2] < 245)
# Or let's inspect row at y=300
for y in range(50, img.shape[0], 50):
    row = img[y, :, :]
    b_min, b_max = row[:,0].min(), row[:,0].max()
    print(f"y={y}: b_min={b_min}, b_max={b_max}")
