from PIL import Image

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_live_6678.png"
im = Image.open(p)

crop_steps = im.crop((20, 200, 1180, 520))
crop_steps.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_6678_steps.png")

# Also crop FAQ section
crop_faq = im.crop((20, 500, 1180, 900))
crop_faq.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\live_6678_faq.png")

print("Saved live_6678_steps.png and live_6678_faq.png")
