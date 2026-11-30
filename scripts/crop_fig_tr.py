from PIL import Image

f = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290747500_80561633.png")
# In f:
# Let's crop Card 1, Card 2, Card 3 top-right corners
# Card 1 x from 59 to 294, y from 46 to 206
c1_tr = f.crop((294 - 90, 46, 294, 46 + 90))
c1_tr.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr1.png")

# Card 2 x from ~300 to ~535, y from 46 to 206
c2_tr = f.crop((535 - 90, 46, 535, 46 + 90))
c2_tr.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr2.png")

# Card 3 x from ~545 to ~780, y from 46 to 206
c3_tr = f.crop((780 - 110, 46, 780, 46 + 110))
c3_tr.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr3.png")

print("Saved fig_tr1, fig_tr2, fig_tr3")
