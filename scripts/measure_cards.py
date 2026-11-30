from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)
h, w, _ = arr.shape

# Card 1 x range
# Background outside cards is white [255, 255, 255] or transparent
# Let's find first column where Card 1 starts
for x in range(w):
    if not np.all(arr[h//2, x] > 250):
        print(f"Card 1 starts at x={x}")
        break

# Card 1 width from Image 2 is 361.75 -> ~362 in 1:1 scale
# In this 1024 width image, let's see how wide the cards are
diff = np.abs(arr.astype(int) - [255, 255, 255]).sum(axis=2)
cards_mask = diff > 20
cols = cards_mask.any(axis=0)
rows = cards_mask.any(axis=1)

print(f"Y bounds: top={np.where(rows)[0][0]}, bottom={np.where(rows)[0][-1]}")
card_height = np.where(rows)[0][-1] - np.where(rows)[0][0] + 1
print(f"Detected card height: {card_height}")

# Find gaps between cards
gaps = []
in_card = False
start_x = 0
for x in range(w):
    if cols[x] and not in_card:
        in_card = True
        start_x = x
    elif not cols[x] and in_card:
        in_card = False
        print(f"Card: x=[{start_x}, {x-1}], width={x - start_x}")
if in_card:
    print(f"Card: x=[{start_x}, {w-1}], width={w - start_x}")
