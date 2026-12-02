"""El landmark'larından jest oranlarını ve imleç yumuşatmasını hesaplayan saf fonksiyonlar."""
import math

# MediaPipe parmak ucu (tip) / eklem (pip) indeksleri: işaret, orta, yüzük, serçe
_FINGER_TIP_PIP = [(8, 6), (12, 10), (16, 14), (20, 18)]


def get_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


class EMAFilter:
    """Dinamik EMA filtresi ile imleç hareketini pürüzsüzleştirir."""

    def __init__(self, start_x, start_y):
        self.x = start_x
        self.y = start_y

    def apply(self, target_x, target_y):
        distance = get_distance((self.x, self.y), (target_x, target_y))
        if distance < 2:
            return self.x, self.y  # Deadzone

        alpha = 0.6 if distance > 100 else 0.3 if distance > 30 else 0.15
        self.x += alpha * (target_x - self.x)
        self.y += alpha * (target_y - self.y)
        return self.x, self.y


def count_open_fingers(landmarks):
    """4 parmağın ucu, eklemin üzerindeyse (y daha küçükse) açık sayılır."""
    return sum(1 for tip, pip in _FINGER_TIP_PIP if landmarks[tip].y < landmarks[pip].y)


def compute_hand_metrics(landmarks, cam_w, cam_h):
    """Parmak koordinatlarını ve başparmağa oranlı mesafeleri döndürür.

    El boyutu çok küçükse (kamera kenarında / belirsiz tespit) None döner.
    """
    wx, wy = int(landmarks[0].x * cam_w), int(landmarks[0].y * cam_h)
    bx, by = int(landmarks[5].x * cam_w), int(landmarks[5].y * cam_h)
    hand_size = get_distance((wx, wy), (bx, by))
    if hand_size < 15:
        return None

    tx, ty = int(landmarks[4].x * cam_w), int(landmarks[4].y * cam_h)   # Baş
    ix, iy = int(landmarks[8].x * cam_w), int(landmarks[8].y * cam_h)   # İşaret
    mx, my = int(landmarks[12].x * cam_w), int(landmarks[12].y * cam_h)  # Orta
    rx, ry = int(landmarks[16].x * cam_w), int(landmarks[16].y * cam_h)  # Yüzük
    px, py = int(landmarks[20].x * cam_w), int(landmarks[20].y * cam_h)  # Serçe

    return {
        "thumb": (tx, ty),
        "index": (ix, iy),
        "middle": (mx, my),
        "ring": (rx, ry),
        "pinky": (px, py),
        "click_ratio": get_distance((ix, iy), (tx, ty)) / hand_size,
        "mclick_ratio": get_distance((mx, my), (tx, ty)) / hand_size,
        "scroll_ratio": get_distance((rx, ry), (tx, ty)) / hand_size,
        "rclick_ratio": get_distance((px, py), (tx, ty)) / hand_size,
    }
