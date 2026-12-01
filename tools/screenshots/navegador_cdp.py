"""Mantém o Chromium do Playwright (perfil isolado deste projeto, fora do repo) aberto com uma porta CDP local.

Uso: python tools/screenshots/navegador_cdp.py [url | --workspace]

Os scripts de automação (tools/screenshots/cdp.py) se conectam em http://127.0.0.1:9333 para navegar, clicar e
fotografar a mesma sessão já logada. A porta escuta só em 127.0.0.1. Fecha quando a janela é fechada.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

PROFILE = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "supply-chain-lakehouse-playwright" / "chromium"
PORTA = int(os.environ.get("CDP_PORT", "9333"))


def main() -> int:
    url = sys.argv[1] if len(sys.argv) > 1 else "about:blank"
    if url == "--workspace":  # endereço do workspace lido do perfil da Databricks CLI, sem passar por linha de comando
        import configparser
        cfg = configparser.ConfigParser()
        cfg.read(Path.home() / ".databrickscfg")
        url = cfg[os.environ.get("DATABRICKS_CONFIG_PROFILE", "supply-chain-lakehouse")]["host"]
    PROFILE.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            str(PROFILE), headless=False, locale="pt-BR", viewport={"width": 1600, "height": 900},
            args=[f"--remote-debugging-port={PORTA}", "--remote-debugging-address=127.0.0.1"])
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(url, wait_until="domcontentloaded")
        print(f"[navegador] CDP em 127.0.0.1:{PORTA}", flush=True)
        try:
            while ctx.pages:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        try:
            ctx.close()
        except Exception:  # noqa: BLE001 - janela já fechada
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
