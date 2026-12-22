"""Junta modelo, motor e exemplo num só arquivo: docs/index.html. Uso: python3 tela/montar.py"""
import base64
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def montar():
    ler = lambda p: (RAIZ / p).read_text(encoding="utf-8")
    exemplo = {"foco": "consentimento algoritmo consumidor", "ficha": ler("exemplos/adi-6387.txt"),
               "obras": json.loads(ler("exemplos/catalogo.json"))["obras"]}
    dados = json.dumps(exemplo, ensure_ascii=False).replace("</", "<\\/")
    fonte = lambda nome: base64.b64encode((RAIZ / f"tela/fontes/{nome}-latin.woff2").read_bytes()).decode()
    estilo = (ler("tela/estilo.css").replace("/*FONTE*/", fonte("InterTight"))
              .replace("/*FONTE-TITULO*/", fonte("InstrumentSerif")))
    return (ler("tela/modelo.html").replace("/*ESTILO*/", estilo)
            .replace("<!--IPE-->", ler("tela/ipe.svg")).replace("/*MOTOR*/", ler("tela/motor.js"))
            .replace("/*EXEMPLO*/null", dados)
            .replace("/*SINONIMOS*/[]", json.dumps(json.loads(ler("tela/sinonimos.json")), ensure_ascii=False)))


if __name__ == "__main__":
    (RAIZ / "docs/index.html").write_text(montar(), encoding="utf-8")
    print("docs/index.html atualizado")
