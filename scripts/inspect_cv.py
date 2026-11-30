import cv2
import numpy as np

# Let's inspect the cards in both images
img_browser = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
img_figma = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")

print("Browser shape:", img_browser.shape)
print("Figma shape:", img_figma.shape)
