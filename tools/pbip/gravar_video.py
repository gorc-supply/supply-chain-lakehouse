"""Grava um vídeo curto (~80 s) navegando pelo relatório aberto no Power BI Desktop.

O ffmpeg que eu tenho no PC (o que vem com o Playwright) não tem o gdigrab; então capturo a janela com o Pillow
(ImageGrab) ~8 vezes por segundo, gravo os JPEG concatenados num arquivo temporário (fluxo MJPEG; esse ffmpeg só tem o
protocolo file, sem pipe) e depois codifico com image2pipe -> VP9/WebM.
O recorte é só a área do relatório e as abas de página: a barra de título (com o nome da conta) fica de fora.

Pré-requisito: o relatório aberto e atualizado (tools/pbip/exportar_pdf.sh deixa assim), janela de 1720x940.
Uso: python tools/pbip/gravar_video.py [saida.webm]
"""
from __future__ import annotations

import ctypes
import glob
import io
import os
import subprocess
import sys
import threading
import time
from ctypes import wintypes
from pathlib import Path

from PIL import ImageGrab

u = ctypes.windll.user32
u.SetProcessDPIAware()
RAIZ = Path(__file__).resolve().parents[2]
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "powerbi" / "export" / "supply-chain-lakehouse.webm"
FFMPEG = sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\ffmpeg-*\ffmpeg-win64.exe")))[-1]
FPS = 8
RECORTE = (60, 250, 1010, 904)  # relativo à janela: canvas do relatório + abas de página

# (segundo, ação, x, y) em coordenadas da janela
ROTEIRO = [
    (6, "mover", 420, 500),    # tendência por categoria (tooltip)
    (11, "mover", 860, 443),   # loja CA_3
    (16, "clicar", 860, 705),  # HOUSEHOLD na variação anual -> filtra a página
    (23, "clicar", 860, 705),  # limpa o filtro
    (27, "clicar", 481, 880),  # aba 2
    (32, "mover", 200, 410),   # célula da matriz
    (37, "mover", 790, 440),   # barra intermittent
    (42, "mover", 300, 690),   # dispersão ADI x CV²
    (48, "clicar", 688, 880),  # aba 3
    (53, "mover", 330, 712),   # Natal
    (58, "mover", 340, 690),   # Thanksgiving
    (63, "mover", 850, 420),   # SNAP Wisconsin FOODS
    (68, "mover", 660, 670),   # elasticidade HOBBIES redução
    (73, "clicar", 296, 880),  # volta para a aba 1
    (80, None, 0, 0),
]


def janela(trecho: str) -> int:
    achadas = []
    proto = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    def cb(h, _):
        if u.IsWindowVisible(h):
            n = u.GetWindowTextLengthW(h)
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            if trecho.lower() in b.value.lower():
                achadas.append(h)
        return True
    u.EnumWindows(proto(cb), 0)
    if not achadas:
        sys.exit("janela do relatório não encontrada")
    return achadas[0]


def main() -> int:
    h = janela("SupplyChainLakehouse")
    u.ShowWindow(h, 9)
    u.SetForegroundWindow(h)
    time.sleep(1)
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    caixa = (r.left + RECORTE[0], r.top + RECORTE[1], r.left + RECORTE[2], r.top + RECORTE[3])
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    bruto = Path(os.environ.get("TEMP", ".")) / "supply-chain-lakehouse-quadros.mjpeg"
    ff = bruto.open("wb")
    parar = threading.Event()

    def capturar():
        proximo = time.time()
        while not parar.is_set():
            img = ImageGrab.grab(bbox=caixa, all_screens=True).convert("RGB")
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=88)
            ff.write(buf.getvalue())
            proximo += 1 / FPS
            time.sleep(max(0, proximo - time.time()))

    t = threading.Thread(target=capturar)
    inicio = time.time()
    t.start()
    for seg, acao, x, y in ROTEIRO:
        time.sleep(max(0, inicio + seg - time.time()))
        if acao is None:
            break
        u.SetCursorPos(r.left + x, r.top + y)
        if acao == "clicar":
            time.sleep(0.15)
            u.mouse_event(0x0002, 0, 0, 0, 0)
            u.mouse_event(0x0004, 0, 0, 0, 0)
    parar.set()
    t.join()
    ff.close()
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg",
                    "-i", f"file:{bruto}", "-c:v", "libvpx-vp9", "-b:v", "900k", "-pix_fmt", "yuv420p",
                    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", str(SAIDA)], check=True)
    bruto.unlink(missing_ok=True)
    print(f"vídeo: {SAIDA} ({SAIDA.stat().st_size / 1024 / 1024:.1f} MB, {time.time() - inicio:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
