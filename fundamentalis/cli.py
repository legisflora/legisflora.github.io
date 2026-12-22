"""Uso: python3 -m fundamentalis ficha.txt --foco "consentimento algoritmo consumidor" """
import argparse
import json
import sys

from .ficha import ler
from .fontes import Catalogo, ErroDeFonte, OpenAlex
from .ligar import ORDEM, ligar
from .relatorio import SECOES, html


def main(argv=None):
    p = argparse.ArgumentParser(prog="fundamentalis", description="Parte de um julgado e encontra a doutrina ligada a ele.")
    p.add_argument("ficha", help="arquivo .txt com a ficha copiada da página do STF")
    p.add_argument("--foco", default="", help="termos da sua pesquisa, para destacar o que interessa")
    p.add_argument("--catalogo", help="usa um catálogo JSON local em vez da internet")
    p.add_argument("--saida", default="relatorio.html", help="arquivo HTML de saída")
    p.add_argument("--json", help="grava também as ligações em JSON")
    a = p.parse_args(argv)
    try:
        with open(a.ficha, encoding="utf-8") as f:
            j = ler(f.read())
        fonte = Catalogo(a.catalogo) if a.catalogo else OpenAlex()
        ls = ligar(j, fonte, a.foco, avisar=lambda m: print("  " + m, file=sys.stderr))
    except (OSError, ValueError, ErroDeFonte) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    nota = "Demonstração com catálogo local: não reflete tudo o que existe na internet." if a.catalogo else ""
    with open(a.saida, "w", encoding="utf-8") as f:
        f.write(html(j, ls, a.foco, nota))
    if a.json:
        dados = [{"tipo": l.tipo, "motivo": l.motivo, "foco": l.foco, "obra": l.obra,
                  "referencia": l.referencia.dict() if l.referencia else None} for l in ls]
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"julgado": j.nome, "ligacoes": dados}, f, ensure_ascii=False, indent=2)
    print(f"{j.nome}: {len(ls)} ligações")
    for t in ORDEM:
        g = [l for l in ls if l.tipo == t]
        print(f"  {SECOES[t][0]}: {len(g)} ({sum(l.obra is not None for l in g)} localizadas, "
              f"{sum(bool(l.obra and l.obra['pdf']) for l in g)} com PDF aberto)")
    print(f"Relatório: {a.saida}")
    return 0
