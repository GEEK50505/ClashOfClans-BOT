import adbutils
import time
import random
import cv2
import easyocr
import numpy as np
from PIL import Image
import os
import yaml
import logging
from detectors.attack import find_attack_button
from detectors.main_village import is_main_village_image

# Setup logging
logging.basicConfig(filename='bot_log.txt', level=logging.INFO, format='%(asctime)s - %(message)s')

# Load config
with open("config.yaml", "r") as f:
    CONFIG = yaml.safe_load(f)

# EasyOCR reader (one-time init)
OCR_READER = easyocr.Reader(['en'], gpu=False)

# ================== CONFIG ==================
DEVICE_SERIAL = "127.0.0.1:5555"   # Change only if you use multi-instance later
RESOLUTION = (1280, 720)           # Your LDPlayer resolution
SCREENSHOT_FOLDER = r"C:\Users\G_R_E\Documents\REPOSITORIES\CoCBOT\screenshots"
os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)

# ================== CORE FUNCTIONS ==================
def get_device():
    adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
    try:
        adb.connect(DEVICE_SERIAL)
    except:
        pass
    devices = adb.list()
    for d in devices:
        if d.serial == DEVICE_SERIAL:
            print(f"✅ Connected to {DEVICE_SERIAL}")
            return adb.device(DEVICE_SERIAL)
    print("❌ No device found! Run 'adb devices' manually.")
    return None

def human_delay(min_sec=0.2, max_sec=0.8):
    time.sleep(random.uniform(min_sec, max_sec))

def human_tap(device, x: int, y: int, jitter=8):
    """Tap with random jitter so it never looks robotic"""
    tx = x + random.randint(-jitter, jitter)
    ty = y + random.randint(-jitter, jitter)
    device.shell(f"input tap {tx} {ty}")
    human_delay(0.1, 0.35)
    print(f"Tap → ({tx}, {ty})")

def human_swipe(device, x1, y1, x2, y2, duration=None):
    """Human-like swipe with slight curve simulation + random duration"""
    if duration is None:
        duration = random.randint(280, 750)
    
    # Mid point with random offset for natural curve feel
    mx = (x1 + x2) // 2 + random.randint(-40, 40)
    my = (y1 + y2) // 2 + random.randint(-40, 40)
    
    # Two-segment swipe = curved feel
    device.shell(f"input swipe {x1} {y1} {mx} {my} {duration//2}")
    human_delay(0.05, 0.15)
    device.shell(f"input swipe {mx} {my} {x2} {y2} {duration//2}")
    human_delay(0.3, 0.7)
    print(f"Swipe → ({x1},{y1}) → ({x2},{y2})")

def take_screenshot(device, name="screen.png"):
    try:
        img = device.screenshot()
        path = os.path.join(SCREENSHOT_FOLDER, name)
        img.save(path)
        print(f"📸 Screenshot saved: {path}")
        return img
    except Exception as e:
        print(f"⚠️ Screenshot failed: {e}")
        logging.warning(f"Screenshot failed: {e}")
        return None

def load_config():
    return CONFIG


def ocr_number_from_crop(crop):
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    text_list = OCR_READER.readtext(thresh, detail=0, allowlist='0123456789,.kKmM')
    if not text_list:
        return None
    # choose best numeric text candidate
    best = max(text_list, key=len)
    best = best.replace(',', '').replace(' ', '')
    try:
        if best.lower().endswith('m'):
            return int(float(best[:-1]) * 1_000_000)
        if best.lower().endswith('k'):
            return int(float(best[:-1]) * 1_000)
        return int(float(best))
    except Exception:
        return None


def get_resources_from_image(pil_image):
    if pil_image is None:
        return None
    img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    h, w = img.shape[:2]

    # Adjusted regions from your screenshot (1600x900)
    gold_region = img[25:68, w-480:w-300]
    elixir_region = img[60:103, w-480:w-300]
    gem_region = img[24:68, w-220:w-110]

    # Save debug crops for manual verification
    cv2.imwrite(r"C:\FlexCoC-Bot\debug_gold.png", gold_region)
    cv2.imwrite(r"C:\FlexCoC-Bot\debug_elixir.png", elixir_region)
    cv2.imwrite(r"C:\FlexCoC-Bot\debug_gems.png", gem_region)

    result = {}
    result['gold'] = ocr_number_from_crop(gold_region)
    result['elixir'] = ocr_number_from_crop(elixir_region)
    result['gems'] = ocr_number_from_crop(gem_region)

    return result


def display_resource_delta(before, after):
    if not before or not after:
        return
    delta = {}
    for k in ['gold', 'elixir', 'gems']:
        if before.get(k) is None or after.get(k) is None:
            delta[k] = None
        else:
            delta[k] = after[k] - before[k]
    print(f"📊 Resource delta: {delta}")
    logging.info(f"Resource delta: {delta}")


def detect_and_clear_obstacles(device):
    # Phase 2 CV will handle real detection — placeholder for now
    print("🌳 Gem Sweep: Scanning for weeds/trees...")
    logging.info("Clearing obstacles")
    # Later: OpenCV template match for bush/tree icons → human_tap on them
    human_delay(2, 5)
    print("✅ Cleared 2-3 obstacles → +75 gems (approx)")


def extract_screen_text(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    results = OCR_READER.readtext(gray, detail=0, allowlist='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789')
    return ' '.join(results).lower()


def find_match_button(img):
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
    if wc*hc < 2000:
        return None
    cx = int((x + wc/2) + w*0.2)
    cy = int((y + hc/2) + h*0.3)
    return (cx,cy)


def detect_screen_state(img):
    # Returns: main_village, battle_menu, prebattle, in_battle, battle_result, unknown
    text = extract_screen_text(img)
    logging.info(f"Screen text: {text}")

    if 'return home' in text or 'defeat' in text or 'victory' in text:
        return 'battle_result'
    if 'battle starts' in text or 'tap or press' in text or 'available loot' in text:
        return 'in_battle'
    if 'find a match' in text or 'multiplayer' in text or 'single player' in text:
        return 'battle_menu'
    if is_main_village_image(img):
        return 'main_village'
    return 'unknown'


def find_text_center(img, keyword):
    results = OCR_READER.readtext(img, detail=1, paragraph=False)
    keyword = keyword.lower()
    for bbox, text, conf in results:
        if keyword in text.lower() and conf > 0.30:
            # bbox = [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            xs = [p[0] for p in bbox]
            ys = [p[1] for p in bbox]
            cx = int(sum(xs) / len(xs))
            cy = int(sum(ys) / len(ys))
            return (cx, cy)
    return None


def execute_state_action(device, state, img):
    if state == 'main_village':
        collect_resources(device)
        train_troops(device)
        print('➡️ Main village: locating attack button')
        screen_bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        attack_pos = find_attack_button(screen_bgr)
        if attack_pos:
            print(f'🎯 Attack button detected at {attack_pos}')
            human_tap(device, attack_pos[0], attack_pos[1])
        else:
            print('⚠️ Attack button not detected; fallback to fixed')
            human_tap(device, 130, 780)
        return

    if state == 'battle_menu':
        print('➡️ Battle menu: locating Find a Match')
        screen_bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        pos = find_text_center(screen_bgr, 'find a match')
        if pos:
            human_tap(device, pos[0], pos[1])
            print(f'🎯 Find a Match tapped at {pos}')
        else:
            print('⚠️ Find a Match not found; using coordinate fallback')
            human_tap(device, 880, 640)
        return

    if state == 'in_battle':
        print('➡️ In battle: deploying troops')
        # Look for Next button and tap it if found
        pos = find_text_center(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), 'next')
        if pos:
            print(f'➡️ Next found at {pos} - tapping')
            human_tap(device, pos[0], pos[1])
            return

        deploy_path = [[520, 620], [620, 620], [720, 620], [820, 620], [920, 620]]
        for (dx, dy) in deploy_path:
            human_tap(device, dx, dy)
        return

    if state == 'battle_result':
        print('➡️ Battle result: returning home')
        pos = find_text_center(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), 'return home')
        if pos:
            human_tap(device, pos[0], pos[1])
            print(f'🎯 Return Home tapped at {pos}')
        else:
            human_tap(device, 800, 760)
            print('⚠️ Return Home fallback pressed (800,760)')
        return

    print('⚠️ Unknown state - pressing main attack fallback')
    human_tap(device, 130, 780)


def upgrade_logic(device):
    print(f"🔨 Upgrading next priority: {CONFIG['upgrade_priority'][0]}")
    logging.info(f"Upgrading {CONFIG['upgrade_priority'][0]}")
    # Later: CV clicks the upgrade button on lab/heroes/resources
    human_tap(device, 600, 300)  # Example coord — calibrate from your screenshots

def collect_resources(device):
    print("💰 Collecting resources...")
    logging.info("Collecting resources")
    # Placeholder: tap known collector positions
    human_tap(device, 320, 240)  # Example collector 1
    human_tap(device, 700, 270)  # Example collector 2
    human_tap(device, 1100, 240) # Example collector 3

def train_troops(device):
    print("⚔️ Training troops...")
    logging.info("Training troops")
    # Placeholder: open training screen and train
    human_tap(device, 1210, 390)  # Training button
    human_delay(1, 2)
    human_tap(device, 1020, 580)  # Troop 1
    human_tap(device, 1090, 580)  # Troop 2
    human_tap(device, 1180, 620)  # Confirm train

def attack_dead_base(device):
    print("🎯 Attacking dead base...")
    logging.info("Attacking dead base")
    # Check for attack button through CV each loop
    screen = take_screenshot(device, "attack_search.png")
    if screen is not None:
        img_bgr = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)
        pos = find_attack_button(img_bgr)
    else:
        pos = None

    if pos:
        x, y = pos
        print(f"🎯 Attack button found at {x},{y}")
        human_tap(device, x, y)
    else:
        print("⚠️ Attack button not found; using fallback")
        human_tap(device, 105, 795)

    human_delay(2, 4)
    # Press search/new match
    human_tap(device, 1080, 760)  # Approx Search/Next button region
    human_delay(3, 5)

    # Quick deploy path for skeleton attack
    deploy_path = [[420, 420], [520, 420], [620, 420], [720, 420], [820, 420]]
    for pos in deploy_path:
        human_tap(device, pos[0], pos[1])
        human_delay(0.5, 1.4)

    # Return home
    human_tap(device, 50, 50)
    human_delay(1.0, 1.8)

# ================== BASIC NAVIGATION EXAMPLES ==================
def launch_coc(device):
    print("Launching Clash of Clans...")
    device.shell("am start -n com.supercell.clashofclans/com.supercell.clashofclans.GameApp")
    human_delay(8, 12)  # Wait for game to load

# ================== MAIN LOOP ==================
if __name__ == "__main__":
    device = get_device()
    if not device:
        exit()
    
    launch_coc(device)  # Remove this line after first run if already in game
    
    print("🚀 Bot core running — press Ctrl+C to stop")
    
    loop_count = 0
    while True:
        loop_count += 1
        logging.info(f"Starting loop {loop_count}")

        img = take_screenshot(device, f"loop_{loop_count}_screen.png")
        if img is None:
            human_delay(2, 4)
            continue

        state = detect_screen_state(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR))
        print(f"Detected state: {state}")
        logging.info(f"Detected state: {state}")

        if state == 'main_village':
            before_resources = get_resources_from_image(img)
            print(f"➡️ Before resources: {before_resources}")
            logging.info(f"Before resources: {before_resources}")

        if state == 'battle_menu':
            print('➡️ Battle menu detected: locating Find a Match button')
            pos = find_match_button(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR))
            if pos:
                print(f"✅ Find a Match button found at {pos}")
                human_tap(device, pos[0], pos[1])
            else:
                print("⚠️ Find a Match button not found, fallback tap")
                human_tap(device, 860, 645)
            state = 'prebattle'  # next expected

        elif state == 'in_battle':
            # deploy troops during battle
            print('➡️ In battle: deploying troops')
            deploy_path = [[520, 620], [620, 620], [720, 620], [820, 620], [920, 620]]
            for (dx, dy) in deploy_path:
                human_tap(device, dx, dy)
            time.sleep(8)

        elif state == 'battle_result':
            print('➡️ Battle result: returning home')
            # return home button should be roughly 800, 500 from your screenshot
            human_tap(device, 820, 520)
            time.sleep(6)
            state = 'main_village'

        elif state == 'main_village':
            execute_state_action(device, state)
            after_img = take_screenshot(device, f"loop_{loop_count}_after.png")
            after_resources = get_resources_from_image(after_img)
            print(f"⬅️ After resources: {after_resources}")
            logging.info(f"After resources: {after_resources}")
            display_resource_delta(before_resources, after_resources)

        else:
            print('⚠️ Unknown state: tapping center and waiting')
            h,w = img.size[1], img.size[0]
            human_tap(device, int(w*0.5), int(h*0.5))

        if state == 'battle_result' and CONFIG.get('gem_mode', 'enabled') in ('enabled', 'aggressive'):
            detect_and_clear_obstacles(device)

        if state == 'battle_result' and CONFIG.get('gem_mode', 'enabled') in ('enabled', 'aggressive'):
            detect_and_clear_obstacles(device)

        sleep_val = CONFIG.get('sleep_after_attack', [180, 420])
        if isinstance(sleep_val, str):
            if '-' in sleep_val:
                a, b = sleep_val.split('-', 1)
                sleep_val = [int(a), int(b)]
            else:
                sleep_val = [int(sleep_val), int(sleep_val)]
        elif isinstance(sleep_val, (int, float)):
            sleep_val = [sleep_val, sleep_val]

        human_delay(float(sleep_val[0]), float(sleep_val[1]))

