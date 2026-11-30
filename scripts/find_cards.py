from PIL import Image
import numpy as np

im = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288661191_ddab4387.png")
arr = np.array(im)

# Look at y=50
row = arr[50, :, :3]
# Find cards by looking at colors:
# Card 1 and Card 2 are light blue #ebf6fe (RGB ~ 235, 246, 254)
# Card 3 is blue gradient ~ #0781ce / #52a9ef (RGB ~ 7, 129, 206)
# Background is dark or light?
for x in range(0, im.width, 20):
    print(f"x={x}: {list(row[x])}")
