from PIL import Image
import numpy as np

im_br = Image.open(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793288642427_431677c9.png")
arr_br = np.array(im_br)
row_br = arr_br[100, :, :3]
print("Browser image width:", im_br.width, "height:", im_br.height)
for x in range(0, im_br.width, 50):
    print(f"x={x}: {list(row_br[x])}")
