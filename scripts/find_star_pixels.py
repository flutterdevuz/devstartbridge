import cv2
import numpy as np

tr3 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr3.png")
print("fig_tr3 shape:", tr3.shape)

# Let's find pixels where star watermark is visible in Card 3:
# Card 3 background is blue gradient (B: ~225, G: ~150, R: ~50)
# Star watermark is bright light cyan/white (B: ~245, G: ~220, R: ~180 or brighter)
# Let's inspect brightness across columns:
# x=0 (left of 110px crop), x=110 (right edge of card)
# y=0 (top edge of card), y=110 (bottom of crop)
for y in range(0, tr3.shape[0], 15):
    for x in range(0, tr3.shape[1], 15):
        b, g, r = tr3[y, x]
        if b > 230 and g > 180: # star pixel!
            print(f"Star pixel at x={x}, y={y}: B={b}, G={g}, R={r}")
