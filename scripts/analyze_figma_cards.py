from PIL import Image
import numpy as np

img_path = r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png'
img = Image.open(img_path).convert('RGB')
w, h = img.size

# Save each card
# Let's find card bounds by looking at non-white or card borders
# There are 3 cards horizontally across width 1024
c1 = img.crop((0, 0, 345, h))
c2 = img.crop((345, 0, 680, h))
c3 = img.crop((680, 0, w, h))

artifact_dir = r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97'
c1.save(f'{artifact_dir}/figma_card1_crop.png')
c2.save(f'{artifact_dir}/figma_card2_crop.png')
c3.save(f'{artifact_dir}/figma_card3_crop.png')

print("Cropped 3 cards successfully")
