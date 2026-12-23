"""Desenha o ipê do fundo em tela/ipe.svg. Uso: python3 tela/ipe.py

Ipê florido não tem folhas: galhos em traço fino e flores só nas pontas."""
import math
import random
from pathlib import Path

FLOR = "M0-1.2C2.6-6.6 7.4-3.4 4.2.1 8.6 2 5.4 7 1.6 4.4 .9 9-4.6 7.6-3.4 3.2-8 3.6-8.2-2.2-3.9-2-5.4-6.6-.6-8 0-1.2Z"


def ipe(semente=2):
    r = random.Random(semente)
    niveis, pontas = {}, []

    def galho(x, y, ang, comp, nivel):
        curva = r.uniform(-.22, .22)
        fx, fy = x + comp * math.cos(ang + curva), y + comp * math.sin(ang + curva)
        mx, my = x + comp * .55 * math.cos(ang - curva * .8), y + comp * .55 * math.sin(ang - curva * .8)
        niveis.setdefault(nivel, []).append(f"M{x:.0f} {y:.0f}Q{mx:.0f} {my:.0f} {fx:.0f} {fy:.0f}")
        if nivel >= 5 or comp < 26:
            pontas.append((fx, fy, 1))
            return
        if nivel >= 4:
            pontas.append((fx, fy, .5))
        n = 2 if nivel > 1 or r.random() < .4 else 3
        abre = .5 if nivel < 2 else .42
        for i in range(n):
            novo = ang + curva + (i - (n - 1) / 2) * 2 * abre / max(1, n - 1) + r.uniform(-.14, .14)
            novo = novo * .94 + (-math.pi / 2) * .06                       # tende a subir, como a copa em taça
            galho(fx, fy, novo, comp * r.uniform(.7, .86), nivel + 1)

    # tronco afinando para cima, com quatro pernadas
    for ang, comp, (x, y) in ((-2.68, 104, (1141, 662)), (-2.02, 122, (1147, 612)), (-1.4, 128, (1152, 588)), (-.62, 112, (1146, 640))):
        galho(x, y, ang, comp, 1)
    tronco = "M1129 902C1139 800 1131 735 1138 660 1141 630 1146 606 1150 586L1154 588C1152 610 1150 634 1149 662 1144 735 1153 800 1147 902Z"

    larguras = {1: 4.6, 2: 3.1, 3: 1.9, 4: 1.2, 5: .8, 6: .6}
    galhos = "".join(f'<path d="{"".join(p)}" stroke-width="{larguras[n]}"/>' for n, p in sorted(niveis.items())) + f'<path class="tronco" d="{tronco}"/>'
    flores = []
    for x, y, peso in pontas:
        for _ in range(round(r.uniform(3, 6) * peso)):
            d, a = 17 * math.sqrt(r.random()), r.uniform(0, 2 * math.pi)
            flores.append((x + d * math.cos(a), y + d * math.sin(a), r.uniform(.6, 1.15), r.randrange(360), r.choice("aaabbc")))
    for _ in range(16):                                                    # pétalas caídas
        flores.append((1138 + r.gauss(0, 150), 893 + r.uniform(-4, 5), r.uniform(.45, .7), r.randrange(360), r.choice("bcc")))
    for x, y in ((930, 690), (1010, 762), (1318, 716), (1262, 806), (1066, 838)):
        flores.append((x, y, .62, r.randrange(360), "b"))
    usos = "".join(f'<use href="#flor" class="{c}" transform="translate({x:.0f} {y:.0f})rotate({g})scale({s:.2f})"/>' for x, y, s, g, c in flores)
    return ('<svg class="ipe" viewBox="699 0 900 900" preserveAspectRatio="xMidYMax meet" aria-hidden="true">'
            f'<defs><path id="flor" d="{FLOR}"/></defs><g class="galhos">{galhos}</g><g class="flores">{usos}</g></svg>\n')


if __name__ == "__main__":
    (Path(__file__).parent / "ipe.svg").write_text(ipe(), encoding="utf-8")
