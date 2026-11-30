from PIL import Image

f1 = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_card1_crop.png').convert('RGBA')
r1 = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_card1_test.png').convert('RGBA')

# Resize r1 to match f1
r1_resized = r1.resize(f1.size, Image.Resampling.LANCZOS)

# Create 50/50 blend
blend = Image.blend(f1, r1_resized, 0.5)
blend.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\card1_blend_check.png')
print("Saved card1_blend_check.png")
