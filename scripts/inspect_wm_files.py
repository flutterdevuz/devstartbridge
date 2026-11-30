from PIL import Image

for name in ['wm1.png', 'wm2.png', 'wm3.png']:
    im = Image.open(f'web/{name}')
    print(name, im.size, im.mode)
    # Save preview in artifacts
    im.save(rf'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\preview_{name}')
print("Saved preview_wm*.png")
