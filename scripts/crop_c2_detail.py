from PIL import Image

im = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
# Let's crop card 2 with high detail
# Card 2 is the middle card
# In im: width is 1024, height is 251
c2 = im.crop((340, 0, 680, 251))
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_detailed.png")
print("Saved c2_detailed.png")
