import cv2
import numpy as np

b2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c2.png")
f2 = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card2.png")

# Let's inspect the watermark in b2:
# What color is the watermark in b2?
# In b2:
wm_area_b2 = b2[10:100, 150:280]
print("b2 watermark area mean color:", wm_area_b2.mean(axis=(0,1)))

# In f2:
wm_area_f2 = f2[10:100, 100:180]
print("f2 watermark area mean color:", wm_area_f2.mean(axis=(0,1)))

# Let's look at the watermark shape in figma card 2:
# What is the watermark in figma card 2?
# Is it a document / pen / paper / pencil / lightning / code?
