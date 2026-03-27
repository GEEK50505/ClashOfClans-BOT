import adbutils
import time
import random
import cv2
import numpy as np
from PIL import Image
import os
import yaml
import logging
from detectors.attack import find_attack_button
from detectors.main_village import is_main_village_image

# Setup logging
logging.basicConfig(filename='test_log.txt', level=logging.INFO, format='%(asctime)s - %(message)s')

# Load config
with open("config.yaml", "r") as f:
    CONFIG = yaml.safe_load(f)

# Copy the functions from bot_core.py for test
def get_device():
    adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
    try:
        adb.connect("127.0.0.1:5555")
    except:
        pass
    devices = adb.list()
    for d in devices:
        if d.serial == "127.0.0.1:5555":
            print(f"✅ Connected to 127.0.0.1:5555")
            return adb.device("127.0.0.1:5555")
    print("❌ No device found!")
    return None

def human_delay(min_sec=0.2, max_sec=0.8):
    time.sleep(random.uniform(min_sec, max_sec))

def human_tap(device, x: int, y: int, jitter=8):
    tx = x + random.randint(-jitter, jitter)
    ty = y + random.randint(-jitter, jitter)
    device.shell(f"input tap {tx} {ty}")
    human_delay(0.1, 0.35)
    print(f"Tap → ({tx}, {ty})")

def collect_resources(device):
    print("💰 Collecting resources...")
    logging.info("Collecting resources")
    human_tap(device, 320, 240)
    human_tap(device, 700, 270)
    human_tap(device, 1100, 240)

def train_troops(device):
    print("⚔️ Training troops...")
    logging.info("Training troops")
    human_tap(device, 1210, 390)
    human_delay(1, 2)
    human_tap(device, 1020, 580)
    human_tap(device, 1090, 580)
    human_tap(device, 1180, 620)

def attack_dead_base(device):
    print("🎯 Attacking dead base...")
    logging.info("Attacking dead base")
    human_tap(device, 105, 795)
    human_delay(2, 4)
    human_tap(device, 600, 400)
    human_delay(3, 5)
    deploy_path = [[320, 320], [400, 320], [480, 320], [560, 320], [640, 320]]
    for pos in deploy_path:
        human_tap(device, pos[0], pos[1])
        human_delay(0.5, 1.4)
    human_tap(device, 50, 50)

def upgrade_logic(device):
    print(f"🔨 Upgrading next priority: {CONFIG['upgrade_priority'][0]}")
    logging.info(f"Upgrading {CONFIG['upgrade_priority'][0]}")
    human_tap(device, 600, 300)

# Test run
if __name__ == "__main__":
    device = get_device()
    if not device:
        exit()
    
    print("🧪 Running farming test cycle...")
    logging.info("Starting test farming cycle")
    
    collect_resources(device)
    train_troops(device)
    attack_dead_base(device)
    upgrade_logic(device)
    
    print("✅ Test cycle complete. Check test_log.txt for logs.")
    logging.info("Test farming cycle complete")