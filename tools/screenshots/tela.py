"""Captura a tela inteira (ou a janela cujo título contém um texto) para conferência visual. Uso de trabalho: grava
fora do repositório, a não ser que um destino em images/ seja passado de propósito (e aí o verify.py confere por OCR).
Uso: python tools/screenshots/tela.py <destino.png> [trecho-do-titulo-da-janela]
"""
import ctypes
import sys
from ctypes import wintypes

from PIL import ImageGrab

ctypes.windll.user32.SetProcessDPIAware()


def janela(trecho: str):
    achadas = []
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    def cb(hwnd, _):
        if ctypes.windll.user32.IsWindowVisible(hwnd):
            n = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buf, n + 1)
            if trecho.lower() in buf.value.lower():
                achadas.append(hwnd)
        return True
    ctypes.windll.user32.EnumWindows(proto(cb), 0)
    return achadas[0] if achadas else None


destino = sys.argv[1]
if len(sys.argv) > 2:
    h = janela(sys.argv[2])
    if not h:
        sys.exit("janela não encontrada")
    ctypes.windll.user32.ShowWindow(h, 9)
    ctypes.windll.user32.SetForegroundWindow(h)
    import time; time.sleep(1.5)
    r = wintypes.RECT(); ctypes.windll.user32.GetWindowRect(h, ctypes.byref(r))
    img = ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom), all_screens=True)
else:
    img = ImageGrab.grab(all_screens=True)
img.save(destino)
print(destino, img.size)
