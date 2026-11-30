from PIL import Image, ImageDraw
import numpy as np

scale = 2
w, h = 362 * scale, 215 * scale

# 1. Card 2
img2 = Image.new('RGB', (w, h), '#ebf6fe')
draw2 = ImageDraw.Draw(img2, 'RGBA')

# Pencil body
pencil_body = [
    (315 * scale, 0),
    (296 * scale, 92 * scale),
    (314 * scale, 126 * scale),
    (320 * scale, 128 * scale),
    (346 * scale, 82 * scale),
    (362 * scale, 0)
]
draw2.polygon(pencil_body, fill='#cae6fc')

# Pencil tip
pencil_tip = [
    (314 * scale, 126 * scale),
    (317 * scale, 136 * scale),
    (320 * scale, 128 * scale)
]
draw2.polygon(pencil_tip, fill='#cae6fc')

img2.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_card2_test.png')

# 2. Card 3
img3 = Image.new('RGB', (w, h), '#4ca6ec')
# draw vertical gradient from #4ca6ec to #0c84d0
for y in range(h):
    t = y / float(h)
    r = int(76 * (1 - t) + 12 * t)
    g = int(166 * (1 - t) + 132 * t)
    b = int(236 * (1 - t) + 208 * t)
    for x in range(w):
        img3.putpixel((x, y), (r, g, b))

draw3 = ImageDraw.Draw(img3, 'RGBA')

def star_quad(cx, cy, rx, ry):
    # 4-pointed sparkle star with curved concave points
    pts = []
    # top point (cx, cy - ry) to left point (cx - rx, cy)
    for i in range(11):
        t = i / 10.0
        x = (1-t)**2 * cx + 2*(1-t)*t * cx + t**2 * (cx - rx)
        y = (1-t)**2 * (cy - ry) + 2*(1-t)*t * cy + t**2 * cy
        pts.append((x, y))
    # left to bottom (cx, cy + ry)
    for i in range(1, 11):
        t = i / 10.0
        x = (1-t)**2 * (cx - rx) + 2*(1-t)*t * cx + t**2 * cx
        y = (1-t)**2 * cy + 2*(1-t)*t * cy + t**2 * (cy + ry)
        pts.append((x, y))
    # bottom to right (cx + rx, cy)
    for i in range(1, 11):
        t = i / 10.0
        x = (1-t)**2 * cx + 2*(1-t)*t * cx + t**2 * (cx + rx)
        y = (1-t)**2 * (cy + ry) + 2*(1-t)*t * cy + t**2 * cy
        pts.append((x, y))
    # right to top
    for i in range(1, 11):
        t = i / 10.0
        x = (1-t)**2 * (cx + rx) + 2*(1-t)*t * cx + t**2 * cx
        y = (1-t)**2 * cy + 2*(1-t)*t * cy + t**2 * (cy - ry)
        pts.append((x, y))
    return pts

s1_pts = star_quad(294 * scale, 25 * scale, 20 * scale, 20 * scale)
draw3.polygon(s1_pts, fill=(255, 255, 255, 75))

s2_pts = star_quad(352 * scale, 28 * scale, 36 * scale, 50 * scale)
draw3.polygon(s2_pts, fill=(255, 255, 255, 75))

img3.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_card3_test.png')
print("Rendered card2 and card3 successfully!")
