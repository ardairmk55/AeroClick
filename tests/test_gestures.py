import gestures


class FakeLandmark:
    def __init__(self, x, y):
        self.x = x
        self.y = y


def make_landmarks(points):
    """index -> (x, y) sözlüğünden 21 elemanlı landmark listesi üretir, eksikler (0, 0)."""
    lm = [FakeLandmark(0.0, 0.0) for _ in range(21)]
    for idx, (x, y) in points.items():
        lm[idx] = FakeLandmark(x, y)
    return lm


def test_get_distance():
    assert gestures.get_distance((0, 0), (3, 4)) == 5.0


def test_ema_filter_deadzone_does_not_move():
    f = gestures.EMAFilter(10, 10)
    x, y = f.apply(10.5, 10.5)  # mesafe < 2 -> deadzone
    assert (x, y) == (10, 10)


def test_ema_filter_moves_toward_target_but_not_fully():
    f = gestures.EMAFilter(0, 0)
    x, y = f.apply(1000, 0)
    assert 0 < x < 1000
    assert y == 0


def test_count_open_fingers_all_open():
    points = {
        8: (0.5, 0.1), 6: (0.5, 0.3),
        12: (0.5, 0.1), 10: (0.5, 0.3),
        16: (0.5, 0.1), 14: (0.5, 0.3),
        20: (0.5, 0.1), 18: (0.5, 0.3),
    }
    assert gestures.count_open_fingers(make_landmarks(points)) == 4


def test_count_open_fingers_fist():
    points = {
        8: (0.5, 0.5), 6: (0.5, 0.3),
        12: (0.5, 0.5), 10: (0.5, 0.3),
        16: (0.5, 0.5), 14: (0.5, 0.3),
        20: (0.5, 0.5), 18: (0.5, 0.3),
    }
    assert gestures.count_open_fingers(make_landmarks(points)) == 0


def test_compute_hand_metrics_returns_none_for_tiny_hand():
    points = {0: (0.5, 0.5), 5: (0.5005, 0.5005)}  # hand_size < 15
    assert gestures.compute_hand_metrics(make_landmarks(points), 640, 480) is None


def test_compute_hand_metrics_pinch_lowers_click_ratio():
    open_points = {
        0: (0.5, 0.9), 5: (0.5, 0.6),
        4: (0.3, 0.8), 8: (0.5, 0.2), 12: (0.55, 0.2), 16: (0.6, 0.2), 20: (0.65, 0.2),
    }
    pinch_points = dict(open_points)
    pinch_points[8] = pinch_points[4]  # işaret parmağı başparmağa dokunuyor

    open_metrics = gestures.compute_hand_metrics(make_landmarks(open_points), 640, 480)
    pinch_metrics = gestures.compute_hand_metrics(make_landmarks(pinch_points), 640, 480)

    assert pinch_metrics["click_ratio"] < open_metrics["click_ratio"]
