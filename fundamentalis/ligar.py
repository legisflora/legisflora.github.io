"""Cria as ligações julgado -> doutrina, separando fato de sugestão.

citada      o acórdão cita a obra (registro do próprio tribunal)
comenta     título ou resumo do trabalho menciona o julgado
indicio     a busca no texto integral apontou o julgado; falta conferir
tema        nenhuma citação; só semelhança de assunto
"""
import math
import re
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher

from .texto import aparentados, normalizar, termos

ORDEM = ["citada", "comenta", "indicio", "tema"]


@dataclass
class Ligacao:
    tipo: str
    obra: dict | None
    motivo: str
    referencia: object = None
    pontos: float = 0.0
    foco: bool = False


def _sobrenomes(autores):
    s = set()
    for a in autores:
        nome = a.split(",")[0] if "," in a else a.split()[-1]
        s.update(p for p in normalizar(nome).split() if p not in ("junior", "neto", "filho"))
    return s


def semelhanca_titulo(a, b):
    a, b = normalizar(a), normalizar(b)
    if not a or not b:
        return 0.0
    curto, longo = sorted((a, b), key=len)
    # título sem subtítulo conta, desde que o trecho comum seja substancial
    if len(curto.split()) >= 4 and longo.startswith(curto + " "):
        return 0.95
    return SequenceMatcher(None, a, b).ratio()


def mesma_obra(ref, obra):
    """Exige título muito parecido E pelo menos um sobrenome de autor em comum."""
    if semelhanca_titulo(ref.titulo, obra["titulo"]) < 0.9:
        return False
    todos = {p for a in obra["autores"] for p in normalizar(a).split()}
    return bool(_sobrenomes(ref.autores) & todos)


def menciona(julgado, texto):
    """'ADI 6387', 'ADI n. 6.387-DF', 'Ação Direta de Inconstitucionalidade 6387'..."""
    n = julgado.numero
    com_ponto = f"{int(n):,}".replace(",", ".")
    nomes = {"ADI": r"ADI|a[cç][aã]o direta de inconstitucionalidade", "RE": r"RE|recurso extraordin[aá]rio",
             "REsp": r"REsp|recurso especial", "ADPF": r"ADPF|argui[cç][aã]o de descumprimento de preceito fundamental",
             "HC": r"HC|habeas corpus"}.get(julgado.classe, re.escape(julgado.classe))
    return bool(re.search(rf"\b(?:{nomes})s?\s*(?:n[º°.o]*\s*)?(?:{n}|{re.escape(com_ponto)})(?!\d|\.\d)", texto or "", re.I))


def _afinidades(consulta, obras):
    docs = [Counter(termos(f"{o['titulo']} {o['titulo']} {o.get('resumo', '')}")) for o in obras]
    q, n = Counter(termos(consulta)), len(docs)
    df = Counter(t for d in docs for t in d)
    idf = {t: math.log(1 + n / df[t]) for t in df}

    def vet(c):
        return {t: (1 + math.log(f)) * idf[t] for t, f in c.items() if t in idf}
    vq = vet(q)
    nq = math.sqrt(sum(v * v for v in vq.values())) or 1
    saida = []
    for d in docs:
        vd = vet(d)
        nd = math.sqrt(sum(v * v for v in vd.values())) or 1
        contrib = {t: vq[t] * vd[t] for t in vd if t in vq}
        saida.append((sum(contrib.values()) / nq / nd, sorted(contrib, key=contrib.get, reverse=True)[:5]))
    return saida


def _sem_subtitulo(titulo):
    """Título principal, se for específico o bastante para uma segunda busca."""
    principal = titulo.split(":")[0].strip()
    return principal if ":" in titulo and len(principal.split()) >= 4 else ""


def ligar(julgado, fonte, foco="", avisar=lambda m: None, max_tema=12):
    ligacoes, vistas = [], set()
    alvo = set(termos(foco))

    def no_foco(*textos):
        presentes = set(termos(" ".join(t or "" for t in textos)))
        return sum(any(aparentados(x, y) for y in presentes) for x in alvo)

    for i, ref in enumerate(julgado.doutrina, 1):
        igual = next((l for l in ligacoes if l.referencia.titulo == ref.titulo
                      and l.referencia.autores == ref.autores), None)
        if igual:                                   # outra edição da mesma obra
            igual.motivo += f" Também citada assim: {ref.original}"
            continue
        avisar(f"Doutrina citada {i}/{len(julgado.doutrina)}: {ref.titulo[:60]}")
        achada = None
        if len(ref.titulo.split()) > 1:
            cand = [o for o in fonte.por_titulo(ref.titulo) if mesma_obra(ref, o)]
            if not cand and (curto := _sem_subtitulo(ref.titulo)):
                cand = [o for o in fonte.por_titulo(curto) if mesma_obra(ref, o)]
            cand.sort(key=lambda o: (bool(o["pdf"]), semelhanca_titulo(ref.titulo, o["titulo"])), reverse=True)
            achada = cand[0] if cand else None
        if achada:
            vistas.add(achada["id"])
        motivo = "Consta do campo Doutrina da ficha do acórdão."
        if achada and ref.ano and achada["ano"] and abs(ref.ano - achada["ano"]) > 1:
            motivo += f" Atenção: o STF cita {ref.ano}; a versão localizada é de {achada['ano']}."
        ligacoes.append(Ligacao("citada", achada, motivo, ref,
                                foco=bool(no_foco(ref.titulo))))

    avisar("Procurando trabalhos que mencionam o julgado")
    for o in fonte.que_mencionam(julgado):
        if o["id"] in vistas:
            continue
        vistas.add(o["id"])
        if menciona(julgado, o["titulo"]):
            t, mot = "comenta", "O título menciona o julgado."
        elif menciona(julgado, o.get("resumo")):
            t, mot = "comenta", "O resumo menciona o julgado."
        else:
            t, mot = "indicio", "A busca no texto integral apontou o julgado. Abra o trabalho para conferir."
        ligacoes.append(Ligacao(t, o, mot, foco=bool(no_foco(o["titulo"], o.get("resumo")))))

    avisar("Procurando trabalhos sobre o mesmo tema")
    consulta = f"{julgado.ementa} {julgado.indexacao}"
    mais_comuns = " ".join(t for t, _ in Counter(termos(julgado.indexacao or julgado.ementa)).most_common(6))
    obras = []
    consultas = [c for c in (foco, mais_comuns) if c]
    for o in [o for c in consultas for o in fonte.por_tema(c)]:
        if o["id"] not in vistas:
            vistas.add(o["id"])
            if menciona(julgado, f"{o['titulo']} . {o.get('resumo', '')}"):
                ligacoes.append(Ligacao("comenta", o, "O título ou o resumo menciona o julgado.",
                                        foco=bool(no_foco(o["titulo"], o.get("resumo")))))
            else:
                obras.append(o)
    temas = []
    for o, (p, comuns) in zip(obras, _afinidades(consulta, obras)):
        n = no_foco(o["titulo"], o.get("resumo"))
        if p > 0.05 or n:
            mot = "Termos em comum com o julgado: " + ", ".join(comuns) + "." if comuns else "Ligado apenas ao foco da pesquisa, não ao julgado."
            temas.append(Ligacao("tema", o, mot, pontos=n + p, foco=bool(n)))
    temas.sort(key=lambda l: l.pontos, reverse=True)
    ligacoes += temas[:max_tema]
    ligacoes.sort(key=lambda l: (ORDEM.index(l.tipo), l.obra is None, not l.foco, -l.pontos))
    return ligacoes
