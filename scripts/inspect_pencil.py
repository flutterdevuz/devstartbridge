import cv2
import numpy as np

tr2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr2.png")
# tr2 is 90x90.
# The card right edge is x=90, top edge is y=0.
# Let's inspect non-background pixels:
bg = tr2[85, 5]
diff = np.linalg.norm(tr2.astype(float) - bg.astype(float), axis=2)
# Find pixels where diff > 20 (pencil shape)
ys, xs = np.where(diff > 20)
print(f"Pencil in 90x90: x from {xs.min()} to {xs.max()}, y from {ys.min()} to {ys.max()}")
