from PIL import Image
import numpy as np

# Let's inspect the colors and contents of c1_figma vs b1_browser
im_fig = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c1_figma.png")
im_br = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\b1_browser.png")

print("Fig c1 size:", im_fig.size)
print("Br b1 size:", im_br.size)
