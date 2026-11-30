from PIL import Image

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290747500_80561633.png"
im = Image.open(p)
print("Figma target size:", im.size)

# Crop Card 1, Card 2, Card 3
# In im: width is around 700, height is around 250
# Let's crop Card 1 with selection
# Let's inspect where Card 1 is
c1 = im.crop((50, 40, 255, 215))
c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\target_card1.png")

c2 = im.crop((260, 40, 465, 215))
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\target_card2.png")

c3 = im.crop((470, 40, 685, 215))
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\target_card3.png")

print("Saved target_card1, 2, 3")
