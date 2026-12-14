import ctypes
from ctypes import wintypes

target = 7008
user32 = ctypes.windll.user32
callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
items = []

@callback_type
def callback(hwnd, _):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == target:
        length = user32.GetWindowTextLengthW(hwnd)
        text = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, text, length + 1)
        items.append((hwnd, bool(user32.IsWindowVisible(hwnd)), text.value))
    return True

user32.EnumWindows(callback, 0)
print(items)
