#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): a bandeja de mudas
da demo (clientes 8, produtos 6, pedidos 12); o GIF faz as mudinhas
brotarem célula a célula, na ordem de semeadura."""
from PIL import Image, ImageDraw, ImageFont
import os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 820, 460
FILEIRAS = [("clientes · 8", 8, (116, 198, 157)),
            ("produtos · 6", 6, (76, 149, 108)),
            ("pedidos · 12", 12, (44, 110, 73))]


def fonte(tam, negrito=False):
    nome = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(nome, tam) if os.path.exists(nome) \
        else ImageFont.load_default()


def cena(brotadas=99):
    img = Image.new("RGB", (W, H), (207, 227, 210))
    d = ImageDraw.Draw(img)
    d.text((410, 38), "ARA 778 · Seed de Desenvolvimento", font=fonte(29, True),
           fill=(47, 62, 44), anchor="mm")
    d.text((410, 70), "26 linhas fictícias · integridade OK · seed 42",
           font=fonte(15), fill=(92, 74, 47), anchor="mm")
    # moldura da bandeja
    d.rounded_rectangle([36, 92, 784, 404], 12, fill=(138, 107, 69),
                        outline=(92, 74, 47), width=6)
    conta = 0
    for i, (nome, qtd, cor) in enumerate(FILEIRAS):
        y = 118 + i * 96
        # etiqueta espetada
        d.rectangle([58, y - 6, 58 + 11 * len(nome) + 16, y + 22], fill=(253, 248, 236),
                    outline=(92, 74, 47), width=2)
        d.text((66, y + 8), nome, font=fonte(15, True), fill=(47, 62, 44),
               anchor="lm")
        for j in range(qtd):
            x = 252 + j * 42
            d.rounded_rectangle([x, y, x + 36, y + 52], 6, fill=(74, 55, 40))
            if conta < brotadas:
                cx = x + 18
                d.line([cx, y + 44, cx, y + 22], fill=cor, width=4)
                d.ellipse([cx - 15, y + 8, cx - 1, y + 22], fill=cor)
                d.ellipse([cx + 1, y + 6, cx + 15, y + 20], fill=cor)
            conta += 1
    d.text((410, 432), "bandeja local em 127.0.0.1:7780 — nenhum dado real, nada sai da máquina",
           font=fonte(14), fill=(47, 62, 44), anchor="mm")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena().save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(round(q * 26 / 11)) for q in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=200, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
