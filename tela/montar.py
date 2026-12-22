"""Junta modelo, motor e exemplo num só arquivo: docs/index.html. Uso: python3 tela/montar.py"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def montar():
    ler = lambda p: (RAIZ / p).read_text(encoding="utf-8")
    exemplo = {"foco": "consentimento algoritmo consumidor", "ficha": ler("exemplos/adi-6387.txt"),
               "obras": json.loads(ler("exemplos/catalogo.json"))["obras"]}
    dados = json.dumps(exemplo, ensure_ascii=False).replace("</", "<\\/")
    return (ler("tela/modelo.html").replace("/*MOTOR*/", ler("tela/motor.js"))
            .replace("/*EXEMPLO*/null", dados))


if __name__ == "__main__":
    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs/index.html").write_text(montar(), encoding="utf-8")
    print("docs/index.html atualizado")
