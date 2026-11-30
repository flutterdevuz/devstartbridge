import cv2
import numpy as np

f_img = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_uploaded.png")
# Let's inspect the entire Figma uploaded image
print("f_img shape:", f_img.shape)

# Let's find Card 1, Card 2, Card 3
# In Figma image:
# Find pixels with color ~ #ebf6fe (BGR: [254, 246, 235])
# Let's search across y=50
for x in range(0, f_img.shape[1], 10):
    b, g, r = f_img[50, x]
    print(f"x={x}: B={b}, G={g}, R={r}")
