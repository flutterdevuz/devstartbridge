from PIL import Image
import numpy as np

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_live_steps_verified.png"
im = Image.open(p)

# Let's crop from y=200 to y=850
crop_steps = im.crop((0, 200, 1200, 850))
crop_steps.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\current_steps_section_verified.png")

# Let's detect card widths and heights
arr = np.array(crop_steps)
# Card 1 is light blue #ebf6fe (RGB 235, 246, 254)
# Let's inspect horizontal line at y=350
row = arr[350, :, :3]
cards_x = np.where((row[:, 0] > 220) & (row[:, 1] > 240) & (row[:, 2] > 250))[0]
print("Found light blue x positions count:", len(cards_x))

# Save a comparison between Figma cards and current verified live cards
f_clean = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_uploaded.png")
c_verified = crop_steps.crop((35, 200, 1165, 460)) # cards row

comp_final = Image.new("RGB", (max(f_clean.width, c_verified.width), f_clean.height + c_verified.height + 30), (255, 255, 255))
comp_final.paste(f_clean, (0, 0))
comp_final.paste(c_verified, (0, f_clean.height + 30))
comp_final.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\steps_figma_vs_live_final.png")
print("Saved steps_figma_vs_live_final.png")
