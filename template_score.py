import sys
from pathlib import Path
import cv2

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from detectors.template_match import match_template_on_image

SCREEN_DIR = ROOT / "screenshots"
TEMPLATE_DIR = ROOT / "templates"

def latest_screenshot():
    files = sorted(SCREEN_DIR.glob("*.png"))
    return files[-1] if files else None

def main():
    ss = latest_screenshot()
    if not ss:
        print("No screenshots found in", SCREEN_DIR)
        return
    img = cv2.imread(str(ss))
    if img is None:
        print("Failed to read screenshot", ss)
        return

    print("Scoring templates against:", ss)
    tpl_files = sorted(TEMPLATE_DIR.glob("*.png"))
    if not tpl_files:
        print("No templates found in", TEMPLATE_DIR)
        return

    scores = []
    for t in tpl_files:
        res = match_template_on_image(img, str(t), threshold=0.0)
        if res:
            cx, cy, score = res
            scores.append((t.name, float(score)))
        else:
            scores.append((t.name, None))

    scores.sort(key=lambda x: (x[1] is None, -(x[1] or 0)))
    for name, sc in scores:
        print(f"{name}: {sc}")

if __name__ == '__main__':
    main()
