"""AeroClick config.json yükleme/kaydetme."""
import json
import logging
import os

logger = logging.getLogger(__name__)

DEFAULT_CONFIG = {
    "camera_index": 0,
    "cam_w": 640,
    "cam_h": 480,
    "frame_r": 100,
    "click_delay": 0.3,
    "click_ratio_threshold": 0.25,
    "mclick_ratio_threshold": 0.25,
    "scroll_ratio_threshold": 0.25,
    "rclick_ratio_threshold": 0.25,
    "idle_margin": 0.05,
    "scroll_delta_px": 10,
    "vol_delta_px": 15,
    "fist_hold_seconds": 1.5,
    "pause_cooldown_seconds": 2.0,
    "monitor_index": -1,
}


def get_config_path(base_dir=None):
    base_dir = base_dir or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "config.json")


def load_config(path):
    """config.json'u yükler, yoksa varsayılanlarla oluşturur."""
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            cfg.update({k: v for k, v in data.items() if k in cfg})
        except (json.JSONDecodeError, OSError):
            logger.exception("config.json okunamadı, varsayılanlar kullanılıyor.")
    else:
        save_config(path, cfg)
    return cfg


def save_config(path, cfg):
    """Config'i config.json'a yazar."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except OSError:
        logger.exception("config.json yazılamadı.")
