from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\card3_stars_exact.png').convert('RGB')
arr = np.array(img)
h, w, _ = arr.shape

# Let's find local peaks of brightness in arr
brightness = arr.mean(axis=2)
# Print a simple ascii art of the stars
chars = " .:-=+*#%@"
step_x = 2
step_y = 2
for y in range(0, h, step_y):
    line = ""
    for x in range(0, w, step_x):
        b = brightness[y, x]
        # normalize between 140 and 200
        val = int(np.clip((b - 140) / 60 * (len(chars) - 1), 0, len(chars) - 1))
        line += chars[val]
    print(line)
