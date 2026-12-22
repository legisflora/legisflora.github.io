"""Lê os arquivos baixados do STJ, inclusive os que vêm com vírgula faltando."""
import json
import zipfile
from pathlib import Path


def abrir(texto, nome=""):
    reparos = 0
    while True:
        try:
            dados = json.loads(texto, strict=False)
            if reparos:
                print("reparado:", nome, reparos)
            return dados
        except json.JSONDecodeError as e:
            if "',' delimiter" not in e.msg or reparos >= 500:
                raise
            if not reparos:
                print("defeito:", nome, repr(texto[max(0, e.pos - 120):e.pos + 60]))
            sobra = texto[e.pos] == "}"                                    # chave repetida; senão, falta a vírgula
            texto = texto[:e.pos] + ("" if sobra else ",") + texto[e.pos + sobra:]
            reparos += 1


def registros(pasta):
    """Um registro por acórdão; o arquivo mais novo prevalece. Devolve {(orgao, id): registro}."""
    todos = {}
    for arq in sorted(Path(pasta).rglob("*")):
        if arq.suffix == ".zip":
            z = zipfile.ZipFile(arq)
            textos = [(i.filename, z.read(i)) for i in z.infolist() if i.filename.endswith(".json")]
        elif arq.suffix == ".json":
            textos = [(arq.name, arq.read_bytes())]
        else:
            continue
        for nome, t in textos:
            try:
                for x in abrir(t.decode("utf-8-sig"), f"{arq.parent.name}/{nome}"):
                    todos[arq.parent.name, x["id"]] = x
            except ValueError as e:
                print("IGNORADO:", arq, nome, e)
    return todos
