"""Prepara os recursos especiais do STJ para a página: docs/dados/. Uso: python3 dados/montar_stj.py PASTA

docs/dados/j/NNN.json  acórdãos cujo número termina em NNN: {numero: [[relator, órgão, julgamento, publicação, uf, ementa, notas], ...]}
docs/dados/i/NNNN.json índice de palavras: {palavra: números em base 36, por diferença; número*2+1 = está no cabeçalho}
docs/dados/sobre.json  data e contagem"""
import json
import re
import shutil
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GAVETAS = 1024
PARADAS = set("""a o as os e de da do das dos em no na nos nas um uma uns umas por para com sem que se ao aos ou ser foi sao
nao sua seu suas seus pelo pela pelos pelas art arts lei inciso alinea recurso especial recursos especiais stj sumula provido desprovido conhecido
parte extensao esta este isso essa esse como mais entre sobre quando qual quais deve ha ainda nessa nesse nesta neste cuja cujo""".split())
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
_RESP = r"(?<![A-Za-z])E?RESP\s*(?:N[.ºO°]*\s*)?"
CITA = re.compile(_RESP + r"(\d[\d.]{2,9}\d)\s*(?:>>)?\s*[-/–]\s*(" + "|".join(UFS) + r")\b", re.I)
LISTA = re.compile(_RESP + r"(\d+)\s+(" + "|".join(UFS) + r")\s+\d{4}/", re.I)


def singular(p):
    for fim, novo in (("oes", "ao"), ("aes", "ao"), ("ais", "al"), ("eis", "el"), ("res", "r"), ("zes", "z"), ("ns", "m"), ("s", "")):
        if len(p) > 4 and p.endswith(fim):
            return p[:-len(fim)] + novo
    return p


def palavras(texto):
    t = unicodedata.normalize("NFD", texto)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return [singular(p) for p in re.findall(r"[a-z0-9]+", t) if len(p) > 1 and p not in PARADAS]


def gaveta(p):
    h = 0
    for c in p:
        h = (h * 31 + ord(c)) % 1000003
    return h % GAVETAS


def paragrafos(ementa):
    """Desfaz a quebra em linhas de ~70 letras e recupera os parágrafos."""
    linhas = [x.rstrip() for x in ementa.replace("\r", "").split("\n")]
    largura = max((len(x.strip()) for x in linhas), default=0)
    saida, ultimo = [], 0
    anterior = ""
    for bruta in linhas:
        x = bruta.strip()
        if not x:
            anterior = ""
            continue
        novo = not saida or not anterior
        if not novo:
            fechou = re.search(r"[.;:!?)\"”]$", anterior) and not re.search(r"(?i)\b(n|nº|art|arts|min|rel|fls?|súmulas?|inc|c)\.?$", anterior)
            m = re.match(r"(\d{1,2})(?:\.\d+)*\s*[.)\-–ª]", x)
            coube = len(anterior) + 1 + len(x.split()[0]) <= largura - 1
            titulo = re.match(r"[IVX]+\s*[.\-–]", anterior) and anterior.isupper()
            if (fechou or titulo) and m and int(m[1]) in (ultimo, ultimo + 1):
                novo = True
            elif fechou and coube and re.match(r"[A-ZÀ-Ý0-9\"“(-]|[a-z]\)", x) and anterior[-1] != ")":
                novo = True
        if novo:
            saida.append(x)
            m = re.match(r"(\d{1,2})\s*[.)\-–]", x)
            if m and int(m[1]) == ultimo + 1:
                ultimo += 1
        else:
            saida[-1] += " " + x
        anterior = x
    return descolar([re.sub(r"\s+", " ", p) for p in saida])


def descolar(ps):
    """Alguns acórdãos vêm com os itens colados: "RECURSO PROVIDO.1. O exercício..."."""
    saida, ultimo = [], 0
    for p in ps:
        m = re.match(r"(\d{1,2})\s*[.)\-–]", p)
        if m:
            ultimo = int(m[1])
        while True:
            m = re.search(rf"(?<=[A-Za-zÀ-ÿ)\"”][.;:]){ultimo + 1}\s?\.\s?(?=[A-ZÀ-Ý\"“])", p)
            if not m:
                break
            saida.append(p[:m.start()].strip())
            p, ultimo = p[m.start():], ultimo + 1
        saida.append(p)
    return saida


def nome(s):
    s = re.sub(r"\(ER [\d/]+\)|\s+", " ", s or "").strip()
    s = s.replace("SECAO", "SEÇÃO").replace("SALVIO DE", "SÁLVIO DE")
    sigla = r"^(TJ|TRF|TRT|STF|STJ|[A-Z]{2}|TJ/?[A-Z]{2})\W*$"
    dentro = False
    saida = []
    for p in s.split(" "):
        dentro = dentro or p.startswith("(")
        if p.lower() in ("de", "da", "do", "das", "dos", "e"):
            saida.append(p.lower())
        elif dentro and re.match(sigla, p.strip("()")):
            saida.append(p)
        else:
            saida.append("-".join(q[:1].upper() + q[1:].lower() if q[:1] != "(" else "(" + q[1:2].upper() + q[2:].lower() for q in p.split("-")))
    return " ".join(saida)


def publicacao(s):
    achados = re.findall(r"(REPDJEN|REPDJE|REPDJ|DJEN|DJE|DJ)\s+DATA:\s*(\d\d/\d\d/\d{4})", (s or "").upper())
    certos = [a for a in achados if not a[0].startswith("REP")] or achados
    if not certos:
        return ""
    veiculo = {"DJE": "DJe", "REPDJE": "REPDJe"}.get(certos[0][0], certos[0][0])
    return f"{veiculo} de {certos[0][1]}"


def notas(v):
    """Notas do STJ, como "Veja os EDcl no REsp 1734541-SE que foram acolhidos com efeitos modificativos."."""
    v = " ".join(map(str, v)) if isinstance(v, list) else str(v or "")
    return re.sub(r"\s+", " ", re.sub(r"<<|>>", "", v)).strip()


def estados(regs):
    votos = defaultdict(Counter)
    for x in regs:
        partes = []
        for campo in ("jurisprudenciaCitada", "acordaosSimilares", "ementa", "notas", "informacoesComplementares", "decisao"):
            v = x.get(campo)
            partes += v if isinstance(v, list) else [v] if v else []
        t = "\n".join(map(str, partes))
        for padrao in (CITA, LISTA):
            for n, uf in padrao.findall(t):
                if uf.isupper():
                    votos[n.replace(".", "").lstrip("0")][uf] += 1
    certo = {}
    for n, c in votos.items():
        (uf, k), total = c.most_common(1)[0], sum(c.values())
        if k == total or (k >= 3 and k / total >= .9):
            certo[n] = uf
    return certo


def montar(regs, destino):
    ufs = estados(regs)
    por_numero, indice = defaultdict(list), defaultdict(set)
    cont = Counter()
    for x in regs:
        if (x.get("siglaClasse") or "").strip() != "REsp" or not (x.get("ementa") or "").strip():
            continue
        n = re.sub(r"\D", "", x["numeroProcesso"]).lstrip("0")
        d = re.sub(r"\D", "", x.get("dataDecisao") or "")
        julg = f"{d[6:8]}/{d[4:6]}/{d[:4]}" if len(d) == 8 else ""
        ps = paragrafos(x["ementa"])
        por_numero[n].append([nome(x["ministroRelator"]), nome(x["nomeOrgaoJulgador"]), julg, publicacao(x.get("dataPublicacao")), ufs.get(n, ""), "\n".join(ps), notas(x.get("notas"))])
        cont["com_notas"] += bool(por_numero[n][-1][6])
        cont["alterados"] += "modificativ" in por_numero[n][-1][6]
        cont["acordaos"] += 1
        cont["com_uf"] += n in ufs
        cont["sem_publicacao"] += not por_numero[n][-1][3]
        cont["sem_julgamento"] += not julg
        cab = [p for p in ps[:3] if sum(c.isupper() for c in p) > .6 * sum(c.isalpha() for c in p)] or ps[:1]
        topo = palavras(" ".join(cab))
        marcadas = set(topo) | {f"{a} {b}" for a, b in zip(topo, topo[1:])}
        for p in marcadas:
            indice[p].add(int(n) * 2 + 1)
        for p in set(palavras(" ".join(ps))) - marcadas:
            indice[p].add(int(n) * 2)
    destino = Path(destino)
    shutil.rmtree(destino, ignore_errors=True)
    (destino / "j").mkdir(parents=True)
    (destino / "i").mkdir()
    grava = lambda arq, d: arq.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8")
    ementas = defaultdict(dict)
    for n, lista in por_numero.items():
        ementas[int(n) % 1000][n] = sorted(lista, key=lambda a: a[2][6:] + a[2][3:5] + a[2][:2], reverse=True)
    for k in range(1000):
        grava(destino / "j" / f"{k:03}.json", ementas.get(k, {}))
    gavetas = defaultdict(dict)
    for p, vs in indice.items():
        if len(vs) == 1 and " " in p:
            continue                                                       # par de palavras único: as palavras soltas já o acham
        vs, ant, nums = sorted(vs), 0, []
        for v in vs:
            nums.append(base36(v - ant))
            ant = v
        gavetas[gaveta(p)][p] = " ".join(nums)
    for k in range(GAVETAS):
        grava(destino / "i" / f"{k:04}.json", gavetas.get(k, {}))
    datas = [a[2] for l in por_numero.values() for a in l if a[2]]
    chave = lambda s: s[6:] + s[3:5] + s[:2]
    sobre = {"acordaos": cont["acordaos"], "de": min(datas, key=chave), "ate": max(datas, key=chave),
             "orgaos": sorted({a[1] for l in por_numero.values() for a in l}), "fonte": "Portal de Dados Abertos do STJ (CC BY)"}
    grava(destino / "sobre.json", sobre)
    return sobre, cont, por_numero


def base36(n):
    d, s = "0123456789abcdefghijklmnopqrstuvwxyz", ""
    while True:
        n, r = divmod(n, 36)
        s = d[r] + s
        if not n:
            return s


if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ / "dados"))
    from ler_stj import registros
    regs = list(registros(sys.argv[1]).values())
    sobre, cont, por = montar(regs, RAIZ / "docs/dados")
    print(sobre, dict(cont))
    ns = [a[6] for l in por.values() for a in l if a[6]]
    print(Counter(re.sub(r"\d[\d.,]*", "9", x)[:90] for x in ns).most_common(60))
    print("tamanho das notas", sum(map(len, ns)))
