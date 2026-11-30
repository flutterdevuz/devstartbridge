from PIL import Image

p1 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png"
p2 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png"

im1 = Image.open(p1)
im2 = Image.open(p2)

# Save resized comparison to artifact directory so we can see
out_path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_compare.png"

# Stack them vertically
w = max(im1.width, im2.width)
total_h = im1.height + im2.height + 20
combined = Image.new("RGBA", (w, total_h), (20, 20, 25, 255))
combined.paste(im1, (0, 0))
combined.paste(im2, (0, im1.height + 20))
combined.save(out_path)
print("Saved to", out_path)
