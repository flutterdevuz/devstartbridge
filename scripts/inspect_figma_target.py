from PIL import Image

p = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793290747500_80561633.png"
im = Image.open(p)
print("Figma image size:", im.size)

# Save to artifacts
im.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_target_exact.png")
