from PIL import Image

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png')
# Card 3 top right: x in [900, 1024], y in [0, 100]
star_crop = img.crop((880, 0, 1024, 100))
star_crop.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\card3_stars_exact.png')
print("Saved card3_stars_exact.png")
