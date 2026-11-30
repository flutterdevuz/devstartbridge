from PIL import Image

p2 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290235571_93ae2cb3.png"
p3 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290247918_abb25da8.png"

im2 = Image.open(p2)
im3 = Image.open(p3)

print("im2 size:", im2.size)
print("im3 size:", im3.size)
