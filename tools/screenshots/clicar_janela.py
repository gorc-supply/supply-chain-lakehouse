"""Clique de mouse numa posição relativa à janela cujo título contém um texto (coordenadas da captura do tela.py).
Uso: python tools/screenshots/clicar_janela.py "<trecho do título>" <x> <y>"""
import ctypes
import sys
import time
from ctypes import wintypes

u = ctypes.windll.user32
u.SetProcessDPIAware()
trecho, x, y = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
achada = []
P = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)


def cb(h, _):
    if u.IsWindowVisible(h):
        n = u.GetWindowTextLengthW(h)
        b = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(h, b, n + 1)
        if trecho.lower() in b.value.lower():
            achada.append(h)
    return True


u.EnumWindows(P(cb), 0)
if not achada:
    sys.exit("janela não encontrada")
h = achada[0]
u.SetForegroundWindow(h)
time.sleep(0.5)
r = wintypes.RECT()
u.GetWindowRect(h, ctypes.byref(r))
u.SetCursorPos(r.left + x, r.top + y)
time.sleep(0.2)
u.mouse_event(0x0002, 0, 0, 0, 0)
u.mouse_event(0x0004, 0, 0, 0, 0)
print("clicado")
