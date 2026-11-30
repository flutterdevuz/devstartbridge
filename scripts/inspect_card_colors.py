from PIL import Image
import numpy as np

img_path = r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png'
img = Image.open(img_path).convert('RGB')
arr = np.array(img)

# Let's inspect colors
print("Card 1 top-left background color:", arr[30, 40])
print("Card 1 bottom-left background color:", arr[190, 40])
print("Card 1 watermark color (top right around x=310, y=50):", arr[50, 310])

print("Card 2 top-left background color:", arr[30, 380])
print("Card 2 watermark color (around x=620, y=50):", arr[50, 620])

print("Card 3 top-left background color:", arr[30, 720])
print("Card 3 bottom-left background color:", arr[190, 720])
print("Card 3 watermark color (star 1 around x=900, y=40):", arr[40, 900])
print("Card 3 watermark color (star 2 around x=960, y=20):", arr[20, 960])
