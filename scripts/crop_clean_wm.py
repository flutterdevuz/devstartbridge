from PIL import Image

c1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card1_clean.png")
c2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card2_clean.png")
c3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_card3_clean.png")

# Watermark in Card 1 is at top right:
wm1 = c1.crop((c1.width - 95, 0, c1.width, 100))
wm2 = c2.crop((c2.width - 95, 0, c2.width, 100))
wm3 = c3.crop((c3.width - 95, 0, c3.width, 100))

wm1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm1_clean.png")
wm2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm2_clean.png")
wm3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\wm3_clean.png")

print("Saved wm1_clean, wm2_clean, wm3_clean")
