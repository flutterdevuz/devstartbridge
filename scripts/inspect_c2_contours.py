import cv2
import numpy as np

img = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_detailed.png")
# Let's inspect where text and graphics are:
# Gray threshold
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# Let's find unique regions
print("Image shape:", img.shape)
# Find bounding boxes of contours
_, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print("Found contours:", len(contours))
for c in contours[:15]:
    x, y, w, h = cv2.boundingRect(c)
    if w > 10 and h > 10:
        print(f"BBox: x={x}, y={y}, w={w}, h={h}")
