"""Çoklu monitör tespiti: imlecin hareket edeceği ekran sınırlarını döner."""
import ctypes
import logging

logger = logging.getLogger(__name__)

try:
    from screeninfo import get_monitors
    HAS_SCREENINFO = True
except ImportError:
    HAS_SCREENINFO = False

# GetSystemMetrics indeksleri: tüm monitörleri kapsayan sanal masaüstü
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79


def _virtual_desktop_bounds():
    user32 = ctypes.windll.user32
    x = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    y = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    w = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    h = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    return x, y, w, h


def list_monitors():
    """(index, name, x, y, width, height) listesi döner. screeninfo kurulu değilse boş liste."""
    if not HAS_SCREENINFO:
        return []
    try:
        return [
            (i, m.name or f"Monitor {i}", m.x, m.y, m.width, m.height)
            for i, m in enumerate(get_monitors())
        ]
    except Exception:
        logger.exception("Monitörler listelenemedi.")
        return []


def get_target_bounds(monitor_index):
    """İmlecin hareket edeceği alanı (x, y, width, height) olarak döner.

    monitor_index == -1: tüm sanal masaüstü (varsayılan, çoklu monitör arası geçişi destekler).
    monitor_index >= 0: screeninfo ile o monitörün sınırları (bulunamazsa sanal masaüstüne düşer).
    """
    if monitor_index >= 0:
        for idx, _name, x, y, w, h in list_monitors():
            if idx == monitor_index:
                return x, y, w, h
        logger.warning(f"monitor_index={monitor_index} bulunamadı, sanal masaüstü kullanılıyor.")
    return _virtual_desktop_bounds()
