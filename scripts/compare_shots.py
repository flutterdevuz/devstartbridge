from PIL import Image
import os

p1 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png"
p2 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png"

im1 = Image.open(p1)
im2 = Image.open(p2)

print("Browser shot size:", im1.size)
print("Figma shot size:", im2.size)

# Let's save a combined comparison or print info
