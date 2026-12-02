"""Sistem tepsisi ikonu ve menüsü."""
import threading

import pystray
from PIL import Image, ImageDraw

COLOR_ACTIVE = (0, 255, 100)
COLOR_PAUSED = (255, 50, 50)
COLOR_ERROR = (255, 180, 0)


def _make_icon_image(color):
    image = Image.new("RGB", (64, 64), color=(0, 0, 0))
    dc = ImageDraw.Draw(image)
    dc.rectangle((16, 16, 48, 48), fill=color)
    return image


class TrayIcon:
    """AeroClickEngine durumuna göre ikon rengini (Yeşil/Kırmızı/Sarı) günceller."""

    def __init__(self, engine):
        self.engine = engine
        self.icon = pystray.Icon(
            "AeroClickUltra",
            _make_icon_image(COLOR_ACTIVE),
            "AeroClick Ultra v5.0",
            self._build_menu(),
        )
        engine.tray_icon = self  # engine.toggle_pause() vb. bunu çağırır

    def _build_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Uyku Modu Aç/Kapat (Yumruk Jesti)", self._on_pause),
            pystray.MenuItem("Kalibrasyonu Başlat", self._on_calibrate),
            pystray.MenuItem("Debug Penceresi (FPS/İskelet) Aç/Kapat", self._on_toggle_debug),
            pystray.MenuItem("Çıkış", self._on_exit),
        )

    def _on_pause(self, icon, item):
        self.engine.toggle_pause()

    def _on_calibrate(self, icon, item):
        threading.Thread(target=self.engine.run_calibration, daemon=True).start()

    def _on_toggle_debug(self, icon, item):
        self.engine.toggle_debug_window()

    def _on_exit(self, icon, item):
        self.engine.is_running = False
        self.icon.stop()

    def refresh(self):
        if self.engine.is_error:
            color = COLOR_ERROR
        elif self.engine.is_paused:
            color = COLOR_PAUSED
        else:
            color = COLOR_ACTIVE
        self.icon.icon = _make_icon_image(color)

    def run(self):
        self.icon.run()
