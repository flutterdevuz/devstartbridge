from PIL import Image

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290235571_93ae2cb3.png"
im = Image.open(p)
print("Image 2 size:", im.size)

# Save to artifacts for inspection
im.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_img2.png")
print("Saved user_img2.png")
