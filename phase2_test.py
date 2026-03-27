import cv2
from detectors.main_village import is_main_village_image
from detectors.attack import find_attack_button
from pathlib import Path

ROOT = Path(__file__).resolve().parent
screenshot_path = ROOT / "screenshots" / "loop_2.png"
img = cv2.imread(str(screenshot_path))
if img is None:
    raise SystemExit(f"Could not load image: {screenshot_path}")

print("== Phase2 Test ==")
print("Image shape:", img.shape)

main_flag = is_main_village_image(img)
print("Main village detected?", main_flag)

attack_pos = find_attack_button(img)
print("Attack button position:", attack_pos)

if attack_pos:
    x, y = attack_pos
    cv2.circle(img, (x, y), 12, (0, 255, 0), 3)
    cv2.putText(img, f"Attack ({x},{y})", (x+15, y-15), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
    out_path = ROOT / "phase2_attack_detected.png"
    cv2.imwrite(str(out_path), img)
    print("Saved annotated image:", out_path)
