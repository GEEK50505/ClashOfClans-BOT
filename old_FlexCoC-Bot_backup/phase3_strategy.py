import time
import random
import yaml
from detectors.attack import find_attack_button
from detectors.main_village import is_main_village_image


def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def human_delay(cfg):
    time.sleep(random.uniform(cfg["safety"]["human_delay_min"], cfg["safety"]["human_delay_max"]))


def collect_resources(device, cfg):
    print("🔄 Collecting resources")
    for coord in cfg["main_village"]["collectors"]:
        x, y = coord
        device.shell(f"input tap {x} {y}")
        time.sleep(0.2)
    human_delay(cfg)


def train_troops(device, cfg):
    print("🛠️ Training troops")
    x_button, y_button = cfg["main_village"]["troops_training_button"]
    device.shell(f"input tap {x_button} {y_button}")
    time.sleep(1.5)

    # Two first troop slots example
    slots = [cfg["main_village"]["troop_1"], cfg["main_village"]["troop_2"]]
    for sx, sy in slots:
        device.shell(f"input tap {sx} {sy}")
        time.sleep(0.28)

    cx, cy = cfg["main_village"]["confirm_train"]
    device.shell(f"input tap {cx} {cy}")
    human_delay(cfg)


def attack_flow(device, img, cfg):
    print("⚔️ Attack flow")
    pos = find_attack_button(img)
    if pos:
        x, y = pos
        print(f"Found Attack button at {x},{y}")
        device.shell(f"input tap {x} {y}")
    else:
        print("Attack button not found, using fallback")
        fx, fy = cfg["main_village"]["attack_button_fallback"]
        device.shell(f"input tap {fx} {fy}")

    time.sleep(5)
    # quick try deploy path
    for dx, dy in cfg["attack"]["deploy_path"]:
        device.shell(f"input tap {dx} {dy}")
        time.sleep(random.uniform(cfg["attack"]["sleep_between_deploy"][0], cfg["attack"]["sleep_between_deploy"][1]))


def decide(device, img, cfg, loop_count):
    # Determine state with detection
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
