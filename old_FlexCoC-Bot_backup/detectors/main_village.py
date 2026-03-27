import cv2
import numpy as np

# Utility functions

def find_color_region(img, lower_hsv, upper_hsv, region=None):
    h, w = img.shape[:2]
    if region:
        x1,y1,x2,y2 = region
        crop = img[y1:y2, x1:x2]
    else:
        crop = img
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(lower_hsv), np.array(upper_hsv))
    return mask, (x1, y1) if region else (0, 0)


def is_main_village_image(img):
    # Look for the main village resource bar color (gold/purple icons)
    h, w = img.shape[:2]
    roi = img[int(h*0.02):int(h*0.12), int(w*0.55):int(w*0.95)]
    # Quick check for purple (elixir bar) + gold cluster
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Elixir purple-ish
    purple_mask = cv2.inRange(hsv, np.array([125, 80, 80]), np.array([165, 255, 255]))
    gold_mask = cv2.inRange(hsv, np.array([15, 90, 140]), np.array([35, 255, 255]))

    purple_area = cv2.countNonZero(purple_mask)
    gold_area = cv2.countNonZero(gold_mask)
    return purple_area > 800 and gold_area > 800
