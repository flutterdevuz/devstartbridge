from PIL import Image

im = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_cards_v23.png")

# Crop the 3 cards row
# In 1200x900, cards are from y=240 to y=520, x from 30 to 1170
crop = im.crop((30, 240, 1170, 520))
crop.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_cards_corner_exact.png")

# Also crop Card 3 corner specifically to see the stars!
# Card 3 is the right-most card (x from ~800 to ~1160)
c3 = crop.crop((crop.width - 380, 0, crop.width, crop.height))
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_card3_corner_exact.png")

print("Saved live_cards_corner_exact.png and live_card3_corner_exact.png")
