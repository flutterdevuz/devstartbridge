from PIL import Image
import numpy as np

tr3 = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\fig_tr3.png")
# Let's save a 3x enlarged view of tr3
tr3_large = tr3.resize((tr3.width * 3, tr3.height * 3), Image.NEAREST)
tr3_large.save(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\tr3_large.png")
print("Saved tr3_large.png, size:", tr3_large.size)
