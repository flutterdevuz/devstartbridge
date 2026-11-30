import cv2
import numpy as np

# Let's inspect wm1_clean, wm2_clean, wm3_clean
wm1 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm1_clean.png")
wm2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm2_clean.png")
wm3 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm3_clean.png")

print("wm1 shape:", wm1.shape)
print("wm2 shape:", wm2.shape)
print("wm3 shape:", wm3.shape)
