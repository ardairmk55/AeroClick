"""AeroClick Ultra giriş noktası: vision thread'i başlatır, tray ikonunu bloklayarak çalıştırır."""
import logging
import threading

from tray import TrayIcon
from vision import AeroClickEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    engine = AeroClickEngine()

    vision_thread = threading.Thread(target=engine.vision_loop)
    vision_thread.start()

    tray = TrayIcon(engine)
    tray.run()  # Çıkış menüsüne basılana kadar bloklar

    engine.is_running = False
    vision_thread.join()


if __name__ == "__main__":
    main()
