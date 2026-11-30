import cv2

f_img = cv2.imread(r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\figma_uploaded.png")

# Let's inspect along x=100 from y=0 to y=187
for y in range(0, f_img.shape[0], 5):
    b, g, r = f_img[y, 100]
    print(f"y={y}: B={b}, G={g}, R={r}")
