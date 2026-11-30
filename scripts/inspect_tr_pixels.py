from PIL import Image
import numpy as np

for name in ['live_tr1', 'live_tr2', 'live_tr3', 'figma_tr1', 'figma_tr2', 'figma_tr3']:
    im = Image.open(rf"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\{name}.png")
    arr = np.array(im)
    # Count non-background pixels
    # In live_tr: background is light blue [235, 246, 254] or gradient [53, 154, 226]
    print(f"{name}: size={im.size}, min={arr[:,:,:3].min(axis=(0,1))}, max={arr[:,:,:3].max(axis=(0,1))}")
