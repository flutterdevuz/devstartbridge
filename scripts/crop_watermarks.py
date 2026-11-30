from PIL import Image
import numpy as np

img = Image.open(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.user_uploaded\media_1793330458549_9f90ab18.png').convert('RGB')
arr = np.array(img)

# Card 1 watermark (avatar): x from 240 to 345, y from 0 to 205
c1_wm = img.crop((220, 0, 345, 205))
c1_wm.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c1_wm.png')

# Card 2 watermark (pencil): x from 560 to 682, y from 0 to 205
c2_wm = img.crop((560, 0, 682, 205))
c2_wm.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c2_wm.png')

# Card 3 watermark (stars): x from 880 to 1018, y from 0 to 205
c3_wm = img.crop((880, 0, 1018, 205))
c3_wm.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\c3_wm.png')

print("Cropped watermarks successfully")
