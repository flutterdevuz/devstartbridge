from PIL import Image

p2 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png"
p1 = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png"

im2 = Image.open(p2)
print("Figma image size:", im2.size)

# Let's see what each card in Figma looks like:
# In Figma image: width is 662, height is 187
# The 3 cards are horizontally arranged.
# Let's crop Card 1, Card 2, Card 3
w = im2.size[0]
card_w = w // 3
c1 = im2.crop((0, 0, card_w, im2.height))
c2 = im2.crop((card_w, 0, card_w*2, im2.height))
c3 = im2.crop((card_w*2, 0, w, im2.height))

c1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c1_figma.png")
c2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_figma.png")
c3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c3_figma.png")
print("Saved Figma cropped cards")

im1 = Image.open(p1)
w1 = im1.size[0]
cw1 = w1 // 3
b1 = im1.crop((0, 0, cw1, im1.height))
b2 = im1.crop((cw1, 0, cw1*2, im1.height))
b3 = im1.crop((cw1*2, 0, w1, im1.height))

b1.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\b1_browser.png")
b2.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\b2_browser.png")
b3.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\b3_browser.png")
print("Saved Browser cropped cards")
