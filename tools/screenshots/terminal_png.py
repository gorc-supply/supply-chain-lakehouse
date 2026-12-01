"""Renderiza texto de terminal (log real) como PNG, com cara de terminal escuro. Usado para os prints 04 e 09.
Uso: python tools/screenshots/terminal_png.py <arquivo.txt> <saida.png> [--titulo "..."] [--ultimas N] [--primeiras N]
"""
import argparse
import re

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("entrada")
ap.add_argument("saida")
ap.add_argument("--titulo", default="")
ap.add_argument("--ultimas", type=int, default=0)
ap.add_argument("--primeiras", type=int, default=0)
a = ap.parse_args()
linhas = open(a.entrada, encoding="utf-8").read().splitlines()
if a.primeiras:
    linhas = linhas[: a.primeiras]
if a.ultimas:
    linhas = linhas[-a.ultimas:]
fonte = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 17)
negrito = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 17)
alt, larg = 24, 10
w = max(len(l) for l in linhas + [a.titulo]) * larg + 60
h = (len(linhas) + 3) * alt + 30
img = Image.new("RGB", (max(w, 900), h), "#0F1720")
d = ImageDraw.Draw(img)
d.rectangle([0, 0, img.width, 34], fill="#1F2A37")
for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
    d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=c)
d.text((90, 8), a.titulo, font=fonte, fill="#C9D1D9")
y = 48
for l in linhas:
    cor = "#C9D1D9"
    if re.search(r"\bPASS\b|\bOK\b|Done\. PASS", l):
        cor = "#7EE787"
    if re.search(r"ERROR=[1-9]|\bERROR\b(?!=)|\bFAIL\b(?!=)", l):
        cor = "#FF7B72"
    if l.startswith("$") or l.startswith(">"):
        cor = "#79C0FF"
    d.text((30, y), l, font=negrito if l.startswith(("$", "Finished", "Done")) else fonte, fill=cor)
    y += alt
img.save(a.saida)
print(a.saida, img.size)
