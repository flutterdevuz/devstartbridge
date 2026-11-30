from PIL import Image

# Let's inspect the top right of user_live_c1, c2, c3
c1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c1.png")
c2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c2.png")
c3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c3.png")

# Crop top-right corner of each card (watermark area)
tr1 = c1.crop((c1.width - 120, 0, c1.width, 120))
tr2 = c2.crop((c2.width - 120, 0, c2.width, 120))
tr3 = c3.crop((c3.width - 120, 0, c3.width, 120))

tr1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_tr1.png")
tr2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_tr2.png")
tr3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_tr3.png")

# Now crop top-right corner of c1_figma, c2_figma, c3_figma
f1 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c1_figma.png")
f2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_figma.png")
f3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c3_figma.png")

ftr1 = f1.crop((f1.width - 80, 0, f1.width, 80))
ftr2 = f2.crop((f2.width - 80, 0, f2.width, 80))
ftr3 = f3.crop((f3.width - 80, 0, f3.width, 80))

ftr1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_tr1.png")
ftr2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_tr2.png")
ftr3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_tr3.png")

print("Saved live and figma tr watermark crops")
