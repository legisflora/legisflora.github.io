"""Lê o campo "Doutrina" da ficha do STF e o separa em referências.

O campo vem como texto corrido, em ABNT, com "______." no lugar do autor (ou do
autor e da obra) repetido. Nada é descartado: `original` guarda sempre o trecho.
"""
import re
from dataclasses import asdict, dataclass, field

M = "A-ZÀ-ÖØ-Þ"
SOBRENOME = rf"[{M}][{M}'’\-]+(?: (?:[{M}][{M}'’\-]+))*"
# Início de referência: SOBRENOME, Nome | SOBRENOME. Título | ______.
INICIO = re.compile(rf"(?:^|(?<=[.)] ))(?=_{{4,}}\.|{SOBRENOME}, [{M}]|[{M}]{{5,}}\. [{M}])")
AUTOR = re.compile(rf"({SOBRENOME}), ")


@dataclass
class Referencia:
    original: str
    autores: list = field(default_factory=list)
    titulo: str = ""
    ano: int | None = None
    tipo: str = "livro ou outro"
    paginas: str = ""

    def dict(self):
        return asdict(self)


def _fim_do_nome(s):
    """Posição em que termina o prenome (e onde começa o título)."""
    palavras_plenas = 0
    for m in re.finditer(r"\S+", s):
        p = m.group()
        if re.fullmatch(rf"[{M}]\.", p):          # inicial: "J."
            if palavras_plenas:                    # "Julie E." encerra o nome
                return m.end()
            continue                               # "J. J. Gomes" continua
        palavras_plenas += 1
        if p.endswith("."):
            return m.end()
    return len(s)


def _autores_e_resto(s):
    autores, resto = [], s
    while (m := AUTOR.match(resto)):
        apos = resto[m.end():]
        pv, fim = apos.find(";"), _fim_do_nome(apos)
        if 0 <= pv < fim:
            autores.append(f"{m.group(1)}, {apos[:pv].strip()}")
            resto = apos[pv + 1:].lstrip()
            continue
        nome = apos[:fim].strip()
        if not re.search(rf"(^| )[{M}]\.$", nome):
            nome = nome.rstrip(".")
        autores.append(f"{m.group(1)}, {nome}")
        return autores, apos[fim:].strip()
    if not autores and (m := re.match(rf"([{M}]{{5,}})\. ", s)):
        return [m.group(1)], s[m.end():]
    return autores, resto


def _titulo(resto):
    # termina no primeiro ponto (ou "?") seguido de maiúscula, número ou fim
    m = re.match(rf"(.+?\?)(?= In: )|(.+?)(?<!\bart)(?<!\bn)\.(?= [{M}\d]|$)", resto)
    return (m.group(1) or m.group(2)).strip() if m else resto.strip(" .")


def _ano(texto):
    sem_url = re.sub(r"https?://\S+", "", texto)
    if (m := re.search(r"\bp\. \d+[\-–]\d+, (1[89]\d\d|20\d\d)\.", sem_url)):
        return int(m.group(1))                      # "p. 193-220, 1890."
    sem_pag = re.sub(r"\bp\. \d[\d\-–]*(?:(?:, | e )\d[\d\-–]*)*", " ", sem_url)
    anos = [int(a) for a in re.findall(r"\b(1[89]\d\d|20\d\d)\b", sem_pag)]
    return anos[-1] if anos else None


def _tipo(texto):
    if re.search(r"no prelo", texto, re.I):
        return "no prelo"
    if re.search(r"\bIn: ", texto):
        return "capítulo"
    if re.search(r"\b(jota|folha de s|conjur|portal)\b", texto, re.I):
        return "imprensa"
    if re.search(r"\bv\. \d|\bn\. \d|\bjournal|\breview|\brevista|zeitschrift|\bJuS\b", texto, re.I):
        return "artigo"
    return "livro ou outro"


def separar(campo):
    """Texto do campo Doutrina -> lista de Referencia."""
    campo = re.sub(r"\s+", " ", campo or "").strip()
    pontos = [m.start() for m in INICIO.finditer(campo)]
    saida, anterior = [], None
    for i, ini in enumerate(pontos):
        bruto = campo[ini:pontos[i + 1] if i + 1 < len(pontos) else None].strip()
        r = Referencia(original=bruto, ano=_ano(bruto), tipo=_tipo(bruto))
        if (m := re.match(r"_{4,}\. ?_{4,}\. ?", bruto)) and anterior:
            r.autores, r.titulo, r.tipo = anterior.autores, anterior.titulo, anterior.tipo
        elif (m := re.match(r"_{4,}\. ?", bruto)) and anterior:
            r.autores, r.titulo = anterior.autores, _titulo(bruto[m.end():])
        else:
            r.autores, resto = _autores_e_resto(bruto)
            r.titulo = _titulo(resto)
        if r.titulo.isdigit() and r.ano == int(r.titulo):
            r.ano = None                            # ex.: ORWELL, George. 1984.
        if (m := re.search(r"\bp\. ([\d][\d\-–, e]*)\.(?: E-book\.)?$", bruto)):
            r.paginas = re.sub(r"(?<=[\-–]\d{3}), (1[89]\d\d|20\d\d)$", "", m.group(1).strip())
        saida.append(r)
        anterior = r
    return saida
