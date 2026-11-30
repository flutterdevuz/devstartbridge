from PIL import Image

im_br = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
# Let's crop each card
# Card 1: x: 10 to 320
# Card 2: x: 330 to 640
# Card 3: x: 650 to 960
c1 = im_br.crop((20, 10, 320, 240))
c2 = im_br.crop((330, 10, 640, 240))
c3 = im_br.crop((650, 10, 960, 240))

c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c1.png")
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c2.png")
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_c3.png")

print("Saved user_live_c1, c2, c3")
