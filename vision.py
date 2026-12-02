"""Kamera + MediaPipe el takibi, jest yorumlama ve kalibrasyon motoru."""
import logging
import time

import cv2
import mediapipe as mp

from config import get_config_path, load_config, save_config
from display import get_target_bounds
from gestures import EMAFilter, compute_hand_metrics, count_open_fingers
from input_control import InputController

DEBUG_WINDOW_NAME = "AeroClick Debug"

logger = logging.getLogger(__name__)


class AeroClickEngine:
    def __init__(self):
        self.config_path = get_config_path()
        self.cfg = load_config(self.config_path)

        # MediaPipe Kurulumu (Yüksek Hassasiyet)
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.8,
            min_tracking_confidence=0.8,
        )

        # Hedef ekran sınırları (tek/çoklu monitör, config["monitor_index"] ile seçilir)
        self.screen_x, self.screen_y, self.screen_w, self.screen_h = get_target_bounds(
            self.cfg["monitor_index"]
        )

        self.cam_w = self.cfg["cam_w"]
        self.cam_h = self.cfg["cam_h"]
        self.frame_r = self.cfg["frame_r"]

        self.input = InputController()
        self.ema = EMAFilter(*self.input.position)

        # Konum ve Durum Değişkenleri
        self.last_click_time = 0
        self.click_delay = self.cfg["click_delay"]
        self.is_dragging = False
        self.scroll_start_y = None
        self.vol_start_y = None

        # Uyku Modu ve Yumruk Jesti Değişkenleri
        self.is_running = True
        self.is_paused = False
        self.is_error = False
        self.fist_start_time = 0
        self.last_pause_toggle = 0
        self.tray_icon = None  # TrayIcon.refresh() çağırmak için

        # Kalibrasyon Değişkenleri
        self.calibration_target = None
        self._calib_buffer = []

        # FPS / Debug Penceresi
        self.show_debug = False
        self._debug_window_open = False
        self.fps = 0.0
        self._last_frame_time = 0.0

    def save_config(self):
        save_config(self.config_path, self.cfg)

    def _refresh_tray(self):
        if self.tray_icon:
            self.tray_icon.refresh()

    def toggle_pause(self):
        """Uyku modunu açar/kapatır ve sistemi uyarır."""
        self.is_paused = not self.is_paused
        self.input.play_sound("pause")
        self._refresh_tray()
        durum = "UYKU MODUNDA" if self.is_paused else "AKTİF"
        logger.info(f"🔄 Durum Değişti: {durum}")

    def toggle_debug_window(self):
        """FPS ve el iskeleti gösteren debug penceresini açar/kapatır.

        cv2 pencere oluşturma/kapatma işlemleri HighGUI thread güvenliği için
        sadece vision_loop thread'inde (_run_loop) yapılır; burada sadece bayrak
        değişir, tray/menü thread'i hiç cv2 çağırmaz.
        """
        self.show_debug = not self.show_debug
        logger.info(f"Debug penceresi: {'AÇIK' if self.show_debug else 'KAPALI'}")

    def _draw_debug_window(self, img, results):
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(img, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
        cv2.putText(img, f"FPS: {self.fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.imshow(DEBUG_WINDOW_NAME, img)
        cv2.waitKey(1)

    def run_calibration(self):
        """Her jest için 3 saniye örnek toplayıp eşikleri config.json'a yazar."""
        if self.is_paused:
            self.toggle_pause()

        steps = [
            ("click", "İşaret parmağı + Başparmağı BİRLEŞTİR ve tut"),
            ("mclick", "Orta parmak + Başparmağı BİRLEŞTİR ve tut"),
            ("scroll", "Yüzük parmağı + Başparmağı BİRLEŞTİR ve tut"),
            ("rclick", "Serçe parmağı + Başparmağı BİRLEŞTİR ve tut"),
        ]
        logger.info("=== KALİBRASYON BAŞLIYOR === Her adım 3 saniye sürer.")
        updates = {}
        for key, instruction in steps:
            logger.info(f"[{key}] {instruction} (3 sn)")
            self._calib_buffer = []
            self.calibration_target = key
            time.sleep(3.0)
            self.calibration_target = None
            samples = list(self._calib_buffer)
            if samples:
                threshold = min(0.35, max(0.12, max(samples) + 0.05))
                updates[f"{key}_ratio_threshold"] = round(threshold, 3)
                logger.info(f"[{key}] örnek={len(samples)} yeni eşik={threshold:.3f}")
            else:
                logger.warning(f"[{key}] örnek alınamadı, mevcut eşik korunuyor.")

        self.cfg.update(updates)
        self.save_config()
        logger.info("=== KALİBRASYON TAMAMLANDI, config.json güncellendi ===")

    def vision_loop(self):
        cap = cv2.VideoCapture(self.cfg["camera_index"])
        if not cap.isOpened():
            logger.error(f"Kamera açılamadı (index {self.cfg['camera_index']}). Bağlı mı, başka uygulama kullanıyor mu kontrol et.")
            self.is_error = True
            self._refresh_tray()
            self.is_running = False
            return

        cap.set(3, self.cam_w)
        cap.set(4, self.cam_h)

        logger.info("🚀 AeroClick Ultra v5.0 Başladı!")
        logger.info("🖐️  Hareketi Durdurmak/Başlatmak için: Elini 1.5 saniye YUMRUK yap.")

        try:
            self._run_loop(cap)
        except Exception:
            logger.exception("vision_loop içinde beklenmeyen hata, döngü durduruldu.")
            self.is_error = True
            self._refresh_tray()
        finally:
            cap.release()
            self.hands.close()
            cv2.destroyAllWindows()

    def _run_loop(self, cap):
        while self.is_running:
            success, img = cap.read()
            if not success:
                logger.warning("Kameradan kare okunamadı, tekrar denenecek.")
                time.sleep(0.05)
                continue

            img = cv2.flip(img, 1)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = self.hands.process(img_rgb)

            now = time.time()
            if self._last_frame_time:
                dt = now - self._last_frame_time
                if dt > 0:
                    instant_fps = 1.0 / dt
                    self.fps = instant_fps if self.fps == 0 else self.fps * 0.9 + instant_fps * 0.1
            self._last_frame_time = now

            if self.show_debug:
                self._draw_debug_window(img, results)
                self._debug_window_open = True
            elif self._debug_window_open:
                try:
                    cv2.destroyWindow(DEBUG_WINDOW_NAME)
                except cv2.error:
                    pass
                self._debug_window_open = False

            if not results.multi_hand_landmarks:
                time.sleep(0.01)  # El yoksa CPU'yu dinlendir
                continue

            landmarks = results.multi_hand_landmarks[0].landmark

            # --- YUMRUK JESTİ İLE UYKU MODU KONTROLÜ ---
            if count_open_fingers(landmarks) == 0:  # El tamamen yumruk
                if self.fist_start_time == 0:
                    self.fist_start_time = time.time()
                elif (time.time() - self.fist_start_time > self.cfg["fist_hold_seconds"]
                        and time.time() - self.last_pause_toggle > self.cfg["pause_cooldown_seconds"]):
                    self.toggle_pause()
                    self.last_pause_toggle = time.time()
                    self.fist_start_time = 0
            else:
                self.fist_start_time = 0  # Yumruk bozulduysa sayacı sıfırla

            if self.is_paused:
                continue

            metrics = compute_hand_metrics(landmarks, self.cam_w, self.cam_h)
            if metrics is None:
                continue

            click_ratio = metrics["click_ratio"]
            mclick_ratio = metrics["mclick_ratio"]
            scroll_ratio = metrics["scroll_ratio"]
            rclick_ratio = metrics["rclick_ratio"]

            # Kalibrasyon modundaysa sadece örnek topla, normal jestleri işlemeye girme
            if self.calibration_target:
                ratio_map = {
                    "click": click_ratio,
                    "mclick": mclick_ratio,
                    "scroll": scroll_ratio,
                    "rclick": rclick_ratio,
                }
                self._calib_buffer.append(ratio_map[self.calibration_target])
                continue

            ix, iy = metrics["index"]
            rx, ry = metrics["ring"]
            mx, my = metrics["middle"]

            # Hedef ve Pürüzsüzleştirme (screen_x/y: secili monitorun sol-ust ofseti)
            target_x = max(min(ix, self.cam_w - self.frame_r), self.frame_r)
            target_x = self.screen_x + (target_x - self.frame_r) * self.screen_w / (self.cam_w - 2 * self.frame_r)

            target_y = max(min(iy, self.cam_h - self.frame_r), self.frame_r)
            target_y = self.screen_y + (target_y - self.frame_r) * self.screen_h / (self.cam_h - 2 * self.frame_r)

            smooth_x, smooth_y = self.ema.apply(target_x, target_y)

            idle_margin = self.cfg["idle_margin"]

            # 1. SOL TIK VE SÜRÜKLE (İşaret + Başparmak)
            if click_ratio < self.cfg["click_ratio_threshold"]:
                if not self.is_dragging:
                    self.input.press_left()
                    self.is_dragging = True
                else:
                    self.input.move_to(smooth_x, smooth_y)
            else:
                if self.is_dragging:
                    self.input.release_left()
                    self.input.play_sound("click")
                    self.is_dragging = False

                # Diğer işlemler yapılmıyorsa fareyi hareket ettir
                if (scroll_ratio > self.cfg["scroll_ratio_threshold"] + idle_margin
                        and rclick_ratio > self.cfg["rclick_ratio_threshold"] + idle_margin
                        and mclick_ratio > self.cfg["mclick_ratio_threshold"] + idle_margin):
                    self.input.move_to(smooth_x, smooth_y)

            # 2. SAĞ TIK (Serçe + Başparmak)
            if rclick_ratio < self.cfg["rclick_ratio_threshold"] and not self.is_dragging:
                if time.time() - self.last_click_time > self.click_delay:
                    self.input.click_right()
                    self.input.play_sound("click")
                    self.last_click_time = time.time()

            # 3. BAĞIL SCROLL (Yüzük + Başparmak)
            if scroll_ratio < self.cfg["scroll_ratio_threshold"] and not self.is_dragging:
                if self.scroll_start_y is None:
                    self.scroll_start_y = ry
                else:
                    delta = self.scroll_start_y - ry
                    if abs(delta) > self.cfg["scroll_delta_px"]:
                        self.input.scroll(1 if delta > 0 else -1)
                        self.scroll_start_y = ry
            else:
                self.scroll_start_y = None

            # 4. SES KONTROLÜ (Orta Parmak + Başparmak)
            if mclick_ratio < self.cfg["mclick_ratio_threshold"] and not self.is_dragging:
                if self.vol_start_y is None:
                    self.vol_start_y = my
                else:
                    delta = self.vol_start_y - my
                    if abs(delta) > self.cfg["vol_delta_px"]:  # Ses değişimi için deadzone
                        if delta > 0:
                            self.input.volume_up()
                        else:
                            self.input.volume_down()
                        self.vol_start_y = my
            else:
                self.vol_start_y = None
