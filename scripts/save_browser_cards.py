from PIL import Image

im1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
# Let's save 3 cards from im1
# im1 width is 1024, height is 251
c1 = im1.crop((0, 0, 340, 251))
c2 = im1.crop((340, 0, 680, 251))
c3 = im1.crop((680, 0, 1024, 251))

c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card1.png")
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card2.png")
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card3.png")

print("Saved browser_card1, 2, 3")
