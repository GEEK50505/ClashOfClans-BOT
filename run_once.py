import cv2
import numpy as np
from pathlib import Path
import bot_core

ROOT = Path(__file__).resolve().parent

def main():
    print("Loading templates...")
    bot_core.load_templates()

    device = bot_core.get_device()
    if not device:
        print("No ADB device found — running in dry mode.")

    # take one screenshot (saved to screenshots/run_once_screen.png)
    img = bot_core.take_screenshot(device, "run_once_screen.png")
    if img is None:
        print("Failed to take screenshot")
        return

    # detect state and run action
    bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    state = bot_core.detect_screen_state(bgr)
    print(f"Detected state: {state}")
    bot_core.execute_state_action(device, state, img)

if __name__ == '__main__':
    main()
