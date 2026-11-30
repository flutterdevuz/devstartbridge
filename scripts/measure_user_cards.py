import cv2
import numpy as np

u = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\user_live_cards.png")
# In u:
# Find light blue regions
# Card 1 and Card 2
row = u[100, :, :]
# Find where cards start and end in u
in_card = False
cards = []
for x in range(u.shape[1]):
    # Check if inside card (not white background [255, 255, 255] or close)
    is_card = not (row[x, 0] > 250 and row[x, 1] > 250 and row[x, 2] > 250)
    if is_card and not in_card:
        start = x
        in_card = True
    elif not is_card and in_card:
        cards.append((start, x, x - start))
        in_card = False
if in_card:
    cards.append((start, u.shape[1], u.shape[1] - start))

print("Cards in user browser (start, end, width):", cards)
