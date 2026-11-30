import math
from PIL import Image, ImageDraw, ImageFont

# Canvas 362 x 215
scale = 2
w, h = 362 * scale, 215 * scale

# 1. Card 1
img1 = Image.new('RGB', (w, h), '#ebf6fe')
draw1 = ImageDraw.Draw(img1, 'RGBA')

# Watermark avatar
# circle cx=332, cy=50, r=28
cx, cy, r = 332 * scale, 50 * scale, 28 * scale
draw1.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#cae6fc')

# Shoulder path: M 362 86 C 322 86 284 116 284 162 C 284 185 296 204 314 215 L 362 215 Z
# Sample bezier
def bezier_pt(p0, p1, p2, p3, t):
    x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
    y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
    return (x, y)

pts = []
pts.append((362 * scale, 86 * scale))
# Bezier 1: from (362, 86) to (284, 162) with c1(322, 86) and c2(284, 116)
for i in range(21):
    t = i / 20.0
    pts.append(bezier_pt((362*scale, 86*scale), (322*scale, 86*scale), (284*scale, 116*scale), (284*scale, 162*scale), t))

# Bezier 2: from (284, 162) to (314, 215) with c1(284, 185) and c2(296, 204)
for i in range(1, 21):
    t = i / 20.0
    pts.append(bezier_pt((284*scale, 162*scale), (284*scale, 185*scale), (296*scale, 204*scale), (314*scale, 215*scale), t))

pts.append((362 * scale, 215 * scale))
draw1.polygon(pts, fill='#cae6fc')

# Badge 01
bx, by, bw, bh = 24 * scale, 24 * scale, 62 * scale, 42 * scale
draw1.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12*scale, fill='#ffffff')

img1.save(r'C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\rendered_card1_test.png')
print("Rendered card1 test successfully!")
