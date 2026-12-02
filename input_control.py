"""Mouse/klavye kontrolü ve sesli geri bildirim (pynput + winsound)."""
from pynput.keyboard import Controller as KeyboardController
from pynput.keyboard import Key
from pynput.mouse import Button
from pynput.mouse import Controller as MouseController

try:
    import winsound
    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False


class InputController:
    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()

    @property
    def position(self):
        return self.mouse.position

    def move_to(self, x, y):
        self.mouse.position = (x, y)

    def press_left(self):
        self.mouse.press(Button.left)

    def release_left(self):
        self.mouse.release(Button.left)

    def click_right(self):
        self.mouse.click(Button.right)

    def scroll(self, dy):
        self.mouse.scroll(0, dy)

    def volume_up(self):
        self.keyboard.press(Key.media_volume_up)
        self.keyboard.release(Key.media_volume_up)

    def volume_down(self):
        self.keyboard.press(Key.media_volume_down)
        self.keyboard.release(Key.media_volume_down)

    def play_sound(self, sound_type="click"):
        """Asenkron ses bildirimleri (sadece Windows)."""
        if not HAS_SOUND:
            return
        if sound_type == "click":
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
        elif sound_type == "pause":
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
