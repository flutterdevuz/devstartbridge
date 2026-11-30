from PIL import Image

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_live_steps_verified.png"
im = Image.open(p)
print("Rendered size:", im.size)

# Find where #qanday-ishlaydi is rendered in 1200x900
# Let's crop from y=200 to y=800
crop_steps = im.crop((0, 200, 1200, 850))
crop_steps.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\current_steps_section.png")
print("Saved current_steps_section.png")
