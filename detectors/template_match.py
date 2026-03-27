import cv2
import numpy as np
from pathlib import Path


def match_template_on_image(img, template_path: str, threshold: float = 0.78):
    tpl = cv2.imread(str(template_path), cv2.IMREAD_COLOR)
    if tpl is None:
        return None
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    tpl_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
    res = cv2.matchTemplate(img_gray, tpl_gray, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
    if max_val < threshold:
        return None
    th, tw = tpl_gray.shape[:2]
    cx = max_loc[0] + tw // 2
    cy = max_loc[1] + th // 2
    return (cx, cy, float(max_val))


def find_best_template_match(img, templates_dir: str, pattern: str = "attack_button_*.png", threshold: float = 0.78):
    p = Path(templates_dir)
    best = None
    for tpl in sorted(p.glob(pattern)):
        res = match_template_on_image(img, str(tpl), threshold)
        if res:
            cx, cy, score = res
            if best is None or score > best[2]:
                best = (cx, cy, score, tpl.name)
    return best
