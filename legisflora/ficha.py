"""Lê a ficha de um acórdão copiada da página do STF (Resultado completo)."""
import re
from dataclasses import dataclass, field

from .referencias import separar

CAMPOS = ["Publicação", "Partes", "Ementa", "Decisão", "Indexação", "Legislação", "Observação",
          "Acórdãos no mesmo sentido", "Tese", "Tema", "Doutrina"]
CLASSES = r"ADI|ADC|ADO|ADPF|RE|ARE|HC|RHC|MS|MI|Rcl|Pet|Inq|AP|ACO|SL|SS|REsp|AREsp|EREsp"


@dataclass
class Julgado:
    classe: str = ""
    numero: str = ""
    titulo: str = ""
    relator: str = ""
    julgamento: str = ""
    orgao: str = ""
    ementa: str = ""
    indexacao: str = ""
    url: str = ""
    doutrina: list = field(default_factory=list)

    @property
    def nome(self):
        return f"{self.classe} {self.numero}".strip()


def ler(texto):
    """Texto da ficha -> Julgado. Cada campo começa numa linha só com o seu nome."""
    texto = texto.replace("\r\n", "\n").replace("\xa0", " ")
    j = Julgado()
    m = re.search(rf"\b({CLASSES})\s*(?:n[º°.]*\s*)?(\d[\d.]*)", texto)
    if not m:
        raise ValueError("Não achei a classe e o número do julgado (ex.: ADI 6387).")
    j.classe, j.numero = m.group(1), m.group(2).replace(".", "")
    j.titulo = texto[m.start():].split("\n", 1)[0].strip()

    def linha(rotulo):
        a = re.search(rf"{rotulo}\s*:?\s*([^\n]+)", texto)
        return a.group(1).strip() if a else ""
    j.relator = linha(r"Relator\(?a?\)?")
    j.orgao = linha("Órgão julgador")
    if (a := re.search(r"Julgamento:\s*(\d\d/\d\d/\d{4})", texto)):
        j.julgamento = a.group(1)
    if (a := re.search(r"https://jurisprudencia\.stf\.jus\.br/\S+", texto)):
        j.url = a.group()

    secoes, atual = {}, None
    for l in texto.split("\n"):
        rotulo = re.sub(r"\s*\(\d+\)\s*$", "", l).strip()
        if rotulo in CAMPOS:
            atual = rotulo
            secoes[atual] = []
        elif l.strip().lower() == "fim do documento":
            atual = None
        elif atual:
            secoes[atual].append(l.strip())
    j.ementa = " ".join(secoes.get("Ementa", [])).strip()
    j.indexacao = " ".join(secoes.get("Indexação", [])).strip()
    j.doutrina = separar(" ".join(secoes.get("Doutrina", [])))
    return j
