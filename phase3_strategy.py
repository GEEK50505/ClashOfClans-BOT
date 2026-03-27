import time
import random
import yaml
from detectors.attack import find_attack_button
from detectors.main_village import is_main_village_image
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_config(path=None):
    p = path or (ROOT / "config.yaml")
    with open(str(p), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def human_delay(cfg):
    time.sleep(random.uniform(cfg.get("safety", {}).get("human_delay_min", 0.2), cfg.get("safety", {}).get("human_delay_max", 0.8)))


def collect_resources(device, cfg):
    print("🔄 Collecting resources")
    for coord in cfg.get("main_village", {}).get("collectors", []):
        x, y = coord
        if device:
            device.shell(f"input tap {x} {y}")
        time.sleep(0.2)
    human_delay(cfg)


def train_troops(device, cfg):
    print("🛠️ Training troops")
    btn = cfg.get("main_village", {}).get("troops_training_button")
    if btn and device:
        x_button, y_button = btn
        device.shell(f"input tap {x_button} {y_button}")
        time.sleep(1.5)

    slots = cfg.get("main_village", {}).get("troop_slots", [])[:2]
    for s in slots:
        if device:
            device.shell(f"input tap {s[0]} {s[1]}")
        time.sleep(0.28)

    confirm = cfg.get("main_village", {}).get("confirm_train")
    if confirm and device:
        cx, cy = confirm
        device.shell(f"input tap {cx} {cy}")
    human_delay(cfg)


def attack_flow(device, img, cfg):
    print("⚔️ Attack flow")
    pos = find_attack_button(img)
    if pos:
        x, y = pos
        print(f"Found Attack button at {x},{y}")
        if device:
            device.shell(f"input tap {x} {y}")
    else:
        print("Attack button not found, using fallback")
        fx, fy = cfg.get("main_village", {}).get("attack_button_fallback", (130,780))
        if device:
            device.shell(f"input tap {fx} {fy}")

    time.sleep(5)
    for dx, dy in cfg.get("attack", {}).get("deploy_path", []):
        if device:
            device.shell(f"input tap {dx} {dy}")
        time.sleep(random.uniform(cfg.get("attack", {}).get("sleep_between_deploy", [0.2,0.6])[0], cfg.get("attack", {}).get("sleep_between_deploy", [0.2,0.6])[1]))


def decide(device, img, cfg, loop_count):
    if is_main_village_image(img):
        print("🏠 confirmed main village")
    else:
        print("⚠️ not sure main village")

    if loop_count % 7 == 0:
        collect_resources(device, cfg)

    if loop_count % 11 == 0:
        train_troops(device, cfg)

    attack_flow(device, img, cfg)
    human_delay(cfg)
