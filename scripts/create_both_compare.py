from PIL import Image

# Let's inspect user live image media_1793288642427_431677c9.png
im1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
im2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")

# Let's save both scaled to same width and side by side
target_w = 900
scale1 = target_w / im1.width
scale2 = target_w / im2.width

r1 = im1.resize((target_w, int(im1.height * scale1)))
r2 = im2.resize((target_w, int(im2.height * scale2)))

both = Image.new("RGB", (target_w, r1.height + r2.height + 30), (255, 255, 255))
both.paste(r1, (0, 0))
both.paste(r2, (0, r1.height + 30))
both.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\both_compare.png")
print("Saved both_compare.png")
