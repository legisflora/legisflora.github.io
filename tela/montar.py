"""Junta modelo, motor e exemplo num só arquivo: docs/index.html. Uso: python3 tela/montar.py"""
import base64
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def acervo():
    sys.path.insert(0, str(RAIZ / "dados"))
    from montar_stj import PARADAS
    return ((RAIZ / "tela/acervo.js").read_text(encoding="utf-8")
            .replace("/*PARADAS*/[]", json.dumps(" ".join(sorted(PARADAS))) + ".split(\" \")"))


def montar():
    ler = lambda p: (RAIZ / p).read_text(encoding="utf-8")
    exemplo = {"foco": "consentimento algoritmo consumidor", "ficha": ler("exemplos/adi-6387.txt"),
               "obras": json.loads(ler("exemplos/catalogo.json"))["obras"]}
    dados = json.dumps(exemplo, ensure_ascii=False).replace("</", "<\\/")
    base64_de = lambda p: base64.b64encode((RAIZ / p).read_bytes()).decode()
    fonte = lambda nome: base64_de(f"tela/fontes/{nome}-latin.woff2")
    acervo_stj = json.loads(ler("docs/dados/sobre.json"))
    estilo = (ler("tela/estilo.css").replace("/*FONTE*/", fonte("InterTight"))
              .replace("/*FONTE-TITULO*/", fonte("InstrumentSerif"))
              .replace("/*FONTE-ITALICO*/", fonte("InstrumentSerif-Italic"))
              .replace("/*GALERIA*/", base64_de("tela/galeria.webp")))
    return (ler("tela/modelo.html").replace("/*ESTILO*/", estilo)
            .replace("<!--MARCA-->", ler("tela/legisflora.svg"))
            .replace("<!--ATE-->", acervo_stj["ate"])
            .replace("<!--TOTAL-->", f'{acervo_stj["acordaos"]:,}'.replace(",", "."))
            .replace("<!--IPE-->", ler("tela/ipe.svg")).replace("/*MOTOR*/", ler("tela/motor.js"))
            .replace("/*ACERVO*/", acervo()).replace("/*PETALAS*/", ler("tela/petalas.js"))
            .replace("/*EXEMPLO*/null", dados)
            .replace("/*SINONIMOS*/[]", json.dumps(json.loads(ler("tela/sinonimos.json")), ensure_ascii=False)))


if __name__ == "__main__":
    (RAIZ / "docs/index.html").write_text(montar(), encoding="utf-8")
    print("docs/index.html atualizado")
