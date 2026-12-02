import json

import config


def test_load_config_creates_default_when_missing(tmp_path):
    path = tmp_path / "config.json"
    cfg = config.load_config(str(path))
    assert path.exists()
    assert cfg == config.DEFAULT_CONFIG


def test_load_config_merges_known_keys_and_drops_unknown(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"click_delay": 0.5, "unknown_key": 123}), encoding="utf-8")
    cfg = config.load_config(str(path))
    assert cfg["click_delay"] == 0.5
    assert "unknown_key" not in cfg


def test_load_config_falls_back_on_corrupt_json(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{bozuk json", encoding="utf-8")
    cfg = config.load_config(str(path))
    assert cfg == config.DEFAULT_CONFIG


def test_save_config_roundtrip(tmp_path):
    path = tmp_path / "config.json"
    cfg = dict(config.DEFAULT_CONFIG)
    cfg["click_delay"] = 0.42
    config.save_config(str(path), cfg)
    reloaded = config.load_config(str(path))
    assert reloaded["click_delay"] == 0.42
