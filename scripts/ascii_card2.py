from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_wm.png').convert('RGB')
arr = np.array(img)
h, w, _ = arr.shape

diff = 235 - arr[:, :, 0]
chars = " .:-=+*#%@"
step_x = 2
step_y = 3
for y in range(0, h, step_y):
    line = ""
    for x in range(0, w, step_x):
        d = diff[y, x]
        val = int(np.clip(d / 40 * (len(chars) - 1), 0, len(chars) - 1))
        line += chars[val]
    print(line)
