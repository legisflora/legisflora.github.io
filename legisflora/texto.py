"""Funções de texto usadas por todos os módulos."""
import re
import unicodedata

VAZIAS = set("""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas
para com sem sob sobre entre e ou que se ao aos à às como mais mas não sua seu suas seus este esta
isso ser é são foi foram ter tem the of and to in is for on an der die das und la el los las y del
direito lei art artigo inc nº n p ed vol brasil brasileiro brasileira análise estudo partir""".split())


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


VAZIAS = {sem_acento(v) for v in VAZIAS}


def normalizar(s):
    """Minúsculas, sem acento e sem pontuação."""
    return re.sub(r"[^a-z0-9]+", " ", sem_acento(s or "").lower()).strip()


def radical(p):
    """Redução simples de plural: suficiente para comparar títulos e ementas."""
    if len(p) > 5 and p.endswith("oes"):
        return p[:-3] + "ao"
    if len(p) > 4 and p.endswith("ais"):
        return p[:-3] + "al"
    if len(p) > 5 and p.endswith("ores"):
        return p[:-2]
    if len(p) > 4 and p.endswith("s") and not p.endswith("ss"):
        return p[:-1]
    return p


def termos(s):
    return [radical(p) for p in normalizar(s).split()
            if p not in VAZIAS and len(p) > 2 and not p.isdigit()]


def aparentados(a, b):
    """'algoritmo' e 'algoritmica' contam como a mesma família (início comum longo)."""
    return a == b or (min(len(a), len(b)) >= 7 and a[:7] == b[:7])
