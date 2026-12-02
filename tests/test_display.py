import display


def test_list_monitors_empty_without_screeninfo(monkeypatch):
    monkeypatch.setattr(display, "HAS_SCREENINFO", False)
    assert display.list_monitors() == []


def test_get_target_bounds_negative_uses_virtual_desktop(monkeypatch):
    monkeypatch.setattr(display, "_virtual_desktop_bounds", lambda: (0, 0, 1920, 1080))
    assert display.get_target_bounds(-1) == (0, 0, 1920, 1080)


def test_get_target_bounds_missing_index_falls_back(monkeypatch):
    monkeypatch.setattr(display, "list_monitors", lambda: [(0, "M0", 0, 0, 1920, 1080)])
    monkeypatch.setattr(display, "_virtual_desktop_bounds", lambda: (0, 0, 1920, 1080))
    assert display.get_target_bounds(5) == (0, 0, 1920, 1080)


def test_get_target_bounds_picks_matching_monitor(monkeypatch):
    monkeypatch.setattr(display, "list_monitors", lambda: [
        (0, "M0", 0, 0, 1920, 1080),
        (1, "M1", 1920, 0, 2560, 1440),
    ])
    assert display.get_target_bounds(1) == (1920, 0, 2560, 1440)
