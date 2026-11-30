import cv2
import numpy as np

# Let's inspect browser card 2 vs figma card 2
# Save high-res comparison
b2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c2.png")
f2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card2.png")

# Resize f2 to match height of b2
scale = b2.shape[0] / f2.shape[0]
f2_res = cv2.resize(f2, (int(f2.shape[1] * scale), b2.shape[0]))

comp2 = np.hstack([b2, f2_res])
cv2.imwrite(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\comp2.png", comp2)
print("Saved comp2.png")
