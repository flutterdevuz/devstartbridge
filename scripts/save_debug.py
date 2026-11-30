from PIL import Image

f2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card2.png")
b2 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\browser_card2.png")

# Let's save a side by side of figma 1,2,3 vs browser 1,2,3
f_all = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")
b_all = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")

print("Figma mode:", f_all.mode, "size:", f_all.size)
print("Browser mode:", b_all.mode, "size:", b_all.size)
