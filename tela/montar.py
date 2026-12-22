"""Junta modelo, motor e exemplo num só arquivo: fundamentalis.html. Uso: python3 tela/montar.py"""
import base64
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def feixe(n=110):
    """Fundo da tela: linhas que saem juntas de um ponto (o julgado) e se abrem (a doutrina)."""
    linhas = []
    for i in range(n):
        t = i / (n - 1)
        a = f"M{1500 - 90 * t:.0f} {-40 + 150 * t:.0f}C{1290 - 330 * t:.0f} {60 + 420 * math.sin(math.pi * t):.0f} {1010 + 330 * t:.0f} {330 + 90 * t:.0f}"
        b = f"{640 + 860 * t:.0f} {960 - 330 * t * t:.0f}"
        linhas.append(f'<path d="{a} {b}" opacity="{.07 + .3 * math.sin(math.pi * t) ** 6 + .16 * t ** 5:.2f}"/>')
    return ('<svg class="feixe" viewBox="0 0 1440 900" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">'
            + "".join(linhas) + "</svg>")


def montar():
    ler = lambda p: (RAIZ / p).read_text(encoding="utf-8")
    exemplo = {"foco": "consentimento algoritmo consumidor", "ficha": ler("exemplos/adi-6387.txt"),
               "obras": json.loads(ler("exemplos/catalogo.json"))["obras"]}
    dados = json.dumps(exemplo, ensure_ascii=False).replace("</", "<\\/")
    fonte = lambda nome: base64.b64encode((RAIZ / f"tela/fontes/{nome}-latin.woff2").read_bytes()).decode()
    estilo = (ler("tela/estilo.css").replace("/*FONTE*/", fonte("InterTight"))
              .replace("/*FONTE-GOTICA*/", fonte("ManufacturingConsent")))
    return (ler("tela/modelo.html").replace("/*ESTILO*/", estilo)
            .replace("<!--FEIXE-->", feixe()).replace("/*MOTOR*/", ler("tela/motor.js"))
            .replace("/*EXEMPLO*/null", dados)
            .replace("/*SINONIMOS*/[]", json.dumps(json.loads(ler("tela/sinonimos.json")), ensure_ascii=False)))


if __name__ == "__main__":
    (RAIZ / "fundamentalis.html").write_text(montar(), encoding="utf-8")
    print("fundamentalis.html atualizado")
