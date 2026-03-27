import cv2
import numpy as np

img_path = r"C:\Users\G_R_E\Documents\REPOSITORIES\CoCBOT\screenshots\loop_2.png"
img = cv2.imread(img_path)
if img is None:
    raise SystemExit(f"File not found: {img_path}")

# The Attack button in CoC is orange, bottom left quadrant.
# We'll search in a region likely around attack button.
h, w = img.shape[:2]
search = img[int(h*0.6):h, 0:int(w*0.5)]

# Convert to HSV and find orange-ish
hsv = cv2.cvtColor(search, cv2.COLOR_BGR2HSV)
# orange range may vary; use broad range
lower = np.array([5, 100, 120])
upper = np.array([25, 255, 255])
mask = cv2.inRange(hsv, lower, upper)

# remove small noise
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

# contours
cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
if not cnts:
    raise SystemExit('No orange contour found for Attack button in search region')

# choose largest contour
cnt = max(cnts, key=cv2.contourArea)
x,y,wc,hc = cv2.boundingRect(cnt)
# approximate attack button center
cx = x + wc//2
cy = y + hc//2
# convert to original coordinates
orig_cx = cx
orig_cy = int(h*0.6) + cy

print(f"Detected area in search crop: x={x}, y={y}, w={wc}, h={hc}")
print(f"Approximate Attack button center: x={orig_cx}, y={orig_cy}")

# optional visualize
vis = search.copy()
cv2.rectangle(vis,(x,y),(x+wc,y+hc),(0,255,0),2)
cv2.circle(vis,(cx,cy),5,(255,0,0),-1)
output_path = r"C:\FlexCoC-Bot\attack_detected.png"
cv2.imwrite(output_path, vis)
print(f"Wrote overlay image to {output_path}")
