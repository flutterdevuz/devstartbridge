import cv2
import numpy as np

img = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")
# Let's inspect the entire image:
# Size is 187x662
# What is on the right side or left side or top?
# Is there a Figma selection outline?
# Let's check for blue selection border: Figma selection border is #0d99ff or similar blue!
b, g, r = img[:, :, 0], img[:, :, 1], img[:, :, 2]
# Blue selection line in Figma:
figma_selection = (b > 240) & (g > 140) & (g < 170) & (r < 30)
y_indices, x_indices = np.where(figma_selection)
print("Figma selection blue pixels count:", len(x_indices))
if len(x_indices) > 0:
    print(f"Selection bbox: x from {x_indices.min()} to {x_indices.max()}, y from {y_indices.min()} to {y_indices.max()}")
