import cv2
import numpy as np

u = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_cards.png")
f = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_target_cards.png")

# Let's inspect the cards in u:
# What are the card boundaries in u?
# In u: width is 1024, height is 275
# Find card borders in u
gray_u = cv2.cvtColor(u, cv2.COLOR_BGR2GRAY)
# In Figma (f): width is 818, height is 207
print("u shape:", u.shape, "f shape:", f.shape)

# Let's find:
# 1. Spacing between cards in Figma vs Browser
# In Figma:
# Card 1: x from 59 to 294 -> width = 235
# Card 2: starts at what x?
# Let's search x around 290-320 in f:
for x in range(290, 320):
    b, g, r = f[100, x]
    # Check where background is
# Let's find card 2 start
for x in range(290, 330):
    if f[100, x, 0] > 230 and f[100, x, 2] < 240: # light blue
        print(f"Card 2 starts around x={x}")
        break
