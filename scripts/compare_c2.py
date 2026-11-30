from PIL import Image
import numpy as np

# Let's inspect the figma card 2 vs user live card 2
f2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_figma.png")
u2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c2.png")

# Let's inspect differences:
# What is the watermark in Figma card 2?
# In Figma card 2, what icon/watermark is at the top right?
# In user live card 2, what icon is at the top right?
print("f2 size:", f2.size, "u2 size:", u2.size)
