from PIL import Image

f = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_uploaded.png")
b = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_uploaded.png")

print("Figma image:", f.size)
print("Browser image:", b.size)

# Let's crop the 3 cards from Figma:
# In Figma:
# Dimensions in Figma:
# Total width: 662, height: 187
# The 3 cards are centered.
# Let's crop:
# Card 1: x: 38 to 235
# Card 2: x: 236 to 433
# Card 3: x: 434 to 631
c1 = f.crop((38, 15, 235, 172))
c2 = f.crop((236, 15, 433, 172))
c3 = f.crop((434, 15, 631, 172))

c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card1_clean.png")
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card2_clean.png")
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card3_clean.png")

print("Clean figma cards saved: width ~", c1.width, "height ~", c1.height, "aspect ratio:", c1.width / c1.height)
# 197 / 157 = 1.25? Wait! Let's check card 1 exact dimensions inside Figma
