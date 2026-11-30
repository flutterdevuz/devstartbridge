import cv2
import numpy as np

# Let's inspect background color in Card 1 & Card 2
wm1 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm1_clean.png")
wm2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm2_clean.png")
wm3 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm3_clean.png")

# Let's inspect corner pixels (which are background)
print("wm1 top-left bg:", wm1[5, 5])
print("wm2 top-left bg:", wm2[5, 5])
print("wm3 top-left bg:", wm3[5, 5])

# In wm1: bg is [254, 246, 235] (BGR: 254 B, 246 G, 235 R) -> #ebf6fe
# The watermark icon pixels have lower brightness (around [252, 228, 189] BGR)
diff1 = np.linalg.norm(wm1.astype(float) - wm1[5, 5].astype(float), axis=2)
print("wm1 max diff:", diff1.max())

diff2 = np.linalg.norm(wm2.astype(float) - wm2[5, 5].astype(float), axis=2)
print("wm2 max diff:", diff2.max())
