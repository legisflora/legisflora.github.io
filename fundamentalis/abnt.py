"""Referência em ABNT (NBR 6023) a partir dos metadados. Sempre conferir."""
from datetime import date

PART = {"de", "da", "do", "das", "dos", "e"}
SUF = {"júnior", "junior", "filho", "neto", "sobrinho", "jr."}
MESES = "jan. fev. mar. abr. maio jun. jul. ago. set. out. nov. dez.".split()


def autor(nome):
    p = nome.split()
    if len(p) < 2:
        return nome.upper()
    n = 2 if p[-1].lower() in SUF and len(p) > 2 else 1
    pren = p[:-n]
    return f"{' '.join(p[-n:]).upper()}, {' '.join(x.lower() if x.lower() in PART else x for x in pren)}"


def titulo(t):
    """Títulos TODOS EM MAIÚSCULAS viram frase; os demais ficam como estão."""
    letras = [c for c in t if c.isalpha()]
    if letras and sum(c.isupper() for c in letras) / len(letras) > 0.7:
        t = t.lower()
        t = t[:1].upper() + t[1:]
        for s in ("stf", "stj", "lgpd", "cdc", "adi"):
            t = " ".join(p.upper() if p.strip(".,:;()") == s else p for p in t.split(" "))
        t = t.replace("lei geral de proteção de dados", "Lei Geral de Proteção de Dados")
    return " ".join(t.split()).replace(" :", ":").rstrip(".")


def referencia(o, hoje=None):
    hoje = hoje or date.today()
    a = o["autores"]
    quem = autor(a[0]) + " et al." if len(a) > 3 else "; ".join(map(autor, a))
    partes = [quem.rstrip(".") + "." if quem else "", titulo(o["titulo"])]
    if partes[1][-1:] not in "?!":
        partes[1] += "."
    fim = ", ".join(str(x) for x in (o.get("revista"), o.get("ano")) if x)
    if fim:
        partes.append(fim + ".")
    link = o.get("doi") or o.get("link")
    if link:
        partes.append(f"Disponível em: {link}. Acesso em: {hoje.day} {MESES[hoje.month - 1]} {hoje.year}.")
    return " ".join(p for p in partes if p)
