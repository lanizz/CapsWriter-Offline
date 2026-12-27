"""麦克风录音和识别共用的悬浮提示。"""

import ctypes
import math
import sys
import time
import struct
from ctypes.wintypes import POINT, RECT, SIZE, HANDLE

import numpy as np
from PIL import Image, ImageDraw

from core.ui.toast_manager import ToastMessageManager


WIDTH, HEIGHT = 164, 40
# 用高分辨率灰度蒙版保留圆角的半透明像素。
CAPSULE = Image.new('L', (WIDTH * 8, HEIGHT * 8))
ImageDraw.Draw(CAPSULE).rounded_rectangle(
    (0, 0, CAPSULE.width - 1, CAPSULE.height - 1), CAPSULE.height // 2, fill=255
)
CAPSULE = CAPSULE.resize((WIDTH, HEIGHT), Image.Resampling.BOX)


class _LayeredWindow:
    """使用 Windows 分层窗口显示预乘 Alpha 位图，保留焦点并允许鼠标穿透。"""

    def __init__(self):
        user32 = ctypes.windll.user32
        gdi = ctypes.windll.gdi32
        work = RECT()
        user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(work), 0)
        x = (work.left + work.right - WIDTH) // 2
        y = work.bottom - HEIGHT - 12
        # WS_EX_LAYERED | NOACTIVATE | TOOLWINDOW | TRANSPARENT | TOPMOST
        user32.CreateWindowExW.restype = HANDLE
        self.hwnd = user32.CreateWindowExW(
            0x080800A8, 'STATIC', '', 0x88000000, x, y, WIDTH, HEIGHT,
            None, None, None, None
        )
        if not self.hwnd:
            raise ctypes.WinError()
        self.dc = gdi.CreateCompatibleDC(None)
        # BITMAPINFOHEADER，负高度表示像素从上到下排列。
        header = struct.pack('<IiiHH6I', 40, WIDTH, -HEIGHT, 1, 32, 0, 0, 0, 0, 0, 0)
        self.bits = ctypes.c_void_p()
        self.bitmap = gdi.CreateDIBSection(self.dc, header, 0, ctypes.byref(self.bits), None, 0)
        if not self.bitmap:
            self.destroy()
            raise ctypes.WinError()
        self.previous = gdi.SelectObject(self.dc, self.bitmap)

    def draw(self, frame):
        pixels = frame.convert('RGBa').tobytes('raw', 'BGRa')
        ctypes.memmove(self.bits, pixels, len(pixels))
        # BLENDFUNCTION: AC_SRC_OVER, 0, 全局不透明度, AC_SRC_ALPHA。
        blend = (ctypes.c_ubyte * 4)(0, 0, 255, 1)
        if not ctypes.windll.user32.UpdateLayeredWindow(
            HANDLE(self.hwnd), None, None, ctypes.byref(SIZE(WIDTH, HEIGHT)),
            self.dc, ctypes.byref(POINT()), 0, blend, 2
        ):
            raise ctypes.WinError()

    def destroy(self):
        gdi = ctypes.windll.gdi32
        if self.bitmap:
            gdi.SelectObject(self.dc, self.previous)
            gdi.DeleteObject(self.bitmap)
        gdi.DeleteDC(self.dc)
        ctypes.windll.user32.DestroyWindow(HANDLE(self.hwnd))


class VoiceIndicator:
    """录音协程更新状态，窗口和动画只在提示窗口的 Tk 线程运行。"""

    def __init__(self):
        self.task_id = None
        self.recognizing = False
        self.level = 0.0
        self.window = None

    def start(self, task_id):
        if sys.platform != 'win32':
            return
        self.level = 0.0
        self.recognizing = False
        self.task_id = task_id
        ToastMessageManager().ui_queue.put(self._show)

    def update_level(self, task_id, samples):
        if self.task_id == task_id and samples.size:
            rms = float(np.sqrt(np.mean(np.square(samples))))
            self.level = min(1.0, math.sqrt(rms * 10))

    def recognize(self, task_id):
        if self.task_id == task_id:
            self.recognizing = True

    def disconnected(self):
        if self.recognizing:
            self.clear()

    def clear(self, task_id=None):
        if task_id is None or self.task_id == task_id:
            self.task_id = None

    def _show(self, root):
        if self.task_id is None or self.window is not None:
            return
        self.window = _LayeredWindow()
        self._animate(root)
        if self.window:
            ctypes.windll.user32.ShowWindow(HANDLE(self.window.hwnd), 4)  # SW_SHOWNOACTIVATE

    def _animate(self, root):
        if self.task_id is None:
            self.window.destroy()
            self.window = None
            return

        frame = self._frame(time.monotonic(), self.level, self.recognizing)
        self.window.draw(frame)
        root.after(40, self._animate, root)

    @staticmethod
    def _frame(now, level, recognizing):
        # 以两倍尺寸绘制，让细线和圆点的边缘更平滑。
        image = Image.new('RGB', (328, 80), '#090a10')
        draw = ImageDraw.Draw(image)
        if recognizing:
            for i in range(7):
                pulse = (1 + math.cos(now * 6 - i * 0.8)) / 2
                radius = round(4 + 4 * pulse)
                x = 92 + i * 24
                color = (184 - i * 13, 96 + i * 3, 255)
                draw.ellipse((x - radius, 40 - radius, x + radius, 40 + radius), color)
        else:
            for i in range(23):
                x = 43 + 11 * i
                envelope = 1 - abs(i - 11) / 14
                wave = 0.65 + 0.35 * math.sin(now * 10 - i * 0.85)
                height = round(4 + envelope * (3 + 27 * level) * wave)
                color = (48 + i * 2, 225 - 5 * i, 244 + i // 2)
                draw.rounded_rectangle((x - 2, 40 - height, x + 2, 40 + height), 2, color)
        frame = image.resize((164, 40), Image.Resampling.BILINEAR)
        frame.putalpha(CAPSULE)
        return frame
