from PIL import Image

f_im = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")
b_im = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")

print("Figma size:", f_im.size)
print("Browser size:", b_im.size)

# Let's save a clear comparison of the two images into artifacts
comp = Image.new("RGB", (max(f_im.width, b_im.width), f_im.height + b_im.height + 40), (255, 255, 255))
comp.paste(f_im, (0, 0))
comp.paste(b_im, (0, f_im.height + 40))
comp.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\comparison_full.png")
print("Saved comparison_full.png")
