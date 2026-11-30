from PIL import Image

p1 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png"
p2 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png"

im1 = Image.open(p1)
im2 = Image.open(p2)

print("im1 size:", im1.size, "im2 size:", im2.size)
# Save preview side by side or check colors/regions
