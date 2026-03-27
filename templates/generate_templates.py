import cv2
import numpy as np
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
# Ensure workspace root is on sys.path so we can import detectors
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from detectors.attack import find_attack_button
SCREEN_DIR = ROOT / "screenshots"
TEMPLATES_DIR = ROOT / "templates"
TEMPLATES_DIR.mkdir(exist_ok=True)


def find_match_button_pos(img):
    h,w = img.shape[:2]
    roi = img[int(h*0.3):int(h*0.75), int(w*0.2):int(w*0.85)]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    lower = np.array([5, 120, 120])
    upper = np.array([30, 255, 255])
    mask = cv2.inRange(hsv, lower, upper)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9,9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    best = max(contours, key=cv2.contourArea)
    x,y,wc,hc = cv2.boundingRect(best)
    if wc*hc < 1500:
        return None
    cx = int((x + wc/2) + w*0.2)
    cy = int((y + hc/2) + h*0.3)
    return (cx, cy)


def crop_region(img, center, size=(160,160)):
    x, y = center
    h, w = img.shape[:2]
    hw, hh = size[0]//2, size[1]//2
    x1 = max(0, x - hw)
    y1 = max(0, y - hh)
    x2 = min(w, x + hw)
    y2 = min(h, y + hh)
    return img[y1:y2, x1:x2]


def main():
    screenshots = sorted(SCREEN_DIR.glob("*.png"))
    if not screenshots:
        print("No screenshots found in", SCREEN_DIR)
        return

    attack_count = 0
    match_count = 0

    for i, path in enumerate(screenshots, start=1):
        img = cv2.imread(str(path))
        if img is None:
            continue

        # Attack button via detector
        try:
            pos = find_attack_button(img)
        except Exception:
            pos = None
        if pos:
            crop = crop_region(img, pos, size=(200,200))
            out = TEMPLATES_DIR / f"attack_button_{attack_count+1}.png"
            cv2.imwrite(str(out), crop)
            attack_count += 1

        # Find-a-match via HSV heuristic
        mpos = find_match_button_pos(img)
        if mpos:
            crop = crop_region(img, mpos, size=(220,120))
            out = TEMPLATES_DIR / f"find_match_{match_count+1}.png"
            cv2.imwrite(str(out), crop)
            match_count += 1

    print(f"Wrote {attack_count} attack templates and {match_count} find-match templates to {TEMPLATES_DIR}")


if __name__ == '__main__':
    main()
