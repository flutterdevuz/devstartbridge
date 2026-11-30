from PIL import Image

im2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")
# im2 width is 662, height is 187
# Let's crop exactly where the 3 cards are in Figma screenshot
# In Figma:
# Let's find card borders:
c1 = im2.crop((50, 20, 240, 175))
c2 = im2.crop((245, 20, 435, 175))
c3 = im2.crop((445, 20, 635, 175))

c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card1.png")
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card2.png")
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card3.png")

print("Saved figma_card1, 2, 3")
