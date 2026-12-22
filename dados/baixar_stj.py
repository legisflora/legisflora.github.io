"""Baixa os espelhos de acórdãos do portal de dados abertos do STJ (CC BY).

Uso: python3 dados/baixar_stj.py PASTA [orgao ...]"""
import json
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://dadosabertos.web.stj.jus.br/api/3/action/package_show?id=espelhos-de-acordaos-"
ORGAOS = ("segunda-secao", "terceira-turma", "quarta-turma")


def pegar(url, tentativas=4):
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "legisflora (https://github.com/legisflora)"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except OSError:
            if i == tentativas - 1:
                raise
            time.sleep(10 * (i + 1))


def baixar(pasta, orgaos=ORGAOS):
    for orgao in orgaos:
        destino = Path(pasta) / orgao
        destino.mkdir(parents=True, exist_ok=True)
        for r in json.loads(pegar(BASE + orgao))["result"]["resources"]:
            nome = r["url"].rsplit("/", 1)[-1]
            arq = destino / nome
            if nome.endswith((".json", ".zip")) and not arq.exists():
                parcial = arq.with_suffix(".parcial")
                parcial.write_bytes(pegar(r["url"]))
                parcial.rename(arq)
                time.sleep(.5)


if __name__ == "__main__":
    baixar(sys.argv[1], sys.argv[2:] or ORGAOS)
