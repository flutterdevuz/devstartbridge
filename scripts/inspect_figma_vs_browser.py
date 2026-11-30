from PIL import Image
import numpy as np

# Let's inspect the watermarks on figma_card1, 2, 3
f1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card1.png")
f2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card2.png")
f3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card3.png")

b1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card1.png")
b2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card2.png")
b3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card3.png")

# Let's compare card 2 specifically:
# In browser_card2: What is the icon/watermark?
# In figma_card2: What is the watermark?
print("f1 size:", f1.size, "b1 size:", b1.size)
print("f2 size:", f2.size, "b2 size:", b2.size)
