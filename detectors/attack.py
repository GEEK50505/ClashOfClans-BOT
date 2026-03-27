import cv2
import numpy as np


def find_attack_button(img):
    """Return approximate (x,y) for the Attack button in main village."""
    h, w = img.shape[:2]
    # bottom-left area where the orange button appears
    x1 = int(w * 0.02)
    y1 = int(h * 0.70)
    x2 = int(w * 0.42)
    y2 = int(h * 0.95)
    crop = img[y1:y2, x1:x2]

    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    lower_orange = np.array([5, 120, 130])
    upper_orange = np.array([25, 255, 255])
    mask = cv2.inRange(hsv, lower_orange, upper_orange)

    # Cleanup
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    best = max(contours, key=cv2.contourArea)
    x, y, w_box, h_box = cv2.boundingRect(best)
    center_x = x1 + x + w_box // 2
    center_y = y1 + y + h_box // 2

    return (center_x, center_y)
