import cv2
import numpy as np

# In Figma:
# Card 1 background is light blue #ebf6fe (RGB 235, 246, 254)
# Card 2 background is light blue #ebf6fe (RGB 235, 246, 254)
# Card 3 background is blue gradient (RGB around 50, 150, 225)
# Watermark in Card 1 and Card 2 is light cyan: #bde4fc (RGB 189, 228, 252)
# Watermark in Card 3 is semi-transparent white/cyan

for idx in [1, 2, 3]:
    img = cv2.imread(rf"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm{idx}_clean.png")
    print(f"wm{idx} shape: {img.shape}")
