import json
from datetime import date
from pathlib import Path

import pytest

from fundamentalis.abnt import autor, referencia
from fundamentalis.cli import main
from fundamentalis.ficha import Julgado, ler
from fundamentalis.fontes import Catalogo, converter
from fundamentalis.ligar import ligar, menciona, mesma_obra
from fundamentalis.referencias import Referencia, separar

EX = Path(__file__).parent.parent / "exemplos"


@pytest.fixture(scope="module")
def julgado():
    return ler((EX / "adi-6387.txt").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def ligacoes(julgado):
    return ligar(julgado, Catalogo(EX / "catalogo.json"), "consentimento algoritmo consumidor")


def test_ficha(julgado):
    assert (julgado.nome, julgado.relator, julgado.julgamento) == ("ADI 6387", "Min. ROSA WEBER", "07/05/2020")
    assert len(julgado.doutrina) == 35


def test_nada_se_perde_na_separacao(julgado):
    campo = (EX / "adi-6387.txt").read_text(encoding="utf-8").split("\nDoutrina\n")[1].split("\nfim do")[0]
    assert " ".join(r.original for r in julgado.doutrina) == campo.strip()


def test_autor_repetido(julgado):
    m = [r for r in julgado.doutrina if r.autores == ["MENDES, Laura Schertel"]]
    assert len(m) == 4 and m[2].titulo.startswith("Habeas data") and m[2].ano == 2018


def test_organizador_nao_vira_referencia(julgado):
    assert sum(r.autores == ["MARTINS, Leonardo"] for r in julgado.doutrina) == 1


@pytest.mark.parametrize("trecho,titulo,ano", [
    ("COHEN, Julie E. What Privacy is For. Harvard Law Review, v. 126, 2013. p. 1931.", "What Privacy is For", 2013),
    ("WARREN, Samuel; BRANDEIS, Louis. The Right to Privacy. Harvard Law Review, v. 4, n. 5, p. 193-220, 1890.", "The Right to Privacy", 1890),
    ("ORWELL, George. 1984.", "1984", None),
    ("SAMPAIO, José Adércio Leite. Comentário ao art. 5º, inciso X. In: Comentários. São Paulo: Saraiva, 2013.", "Comentário ao art. 5º, inciso X", 2013),
])
def test_referencias(trecho, titulo, ano):
    r, = separar(trecho)
    assert (r.titulo, r.ano) == (titulo, ano)


def test_campo_vazio():
    assert separar("") == []


@pytest.mark.parametrize("texto,ok", [
    ("julgamento da ADI Nº 6387", True), ("na ADI 6.387-DF", True), ("ADI n. 6.387", True),
    ("Ação Direta de Inconstitucionalidade 6387", True),
    ("ADI 63871", False), ("ADI 638", False), ("RE 6387", False), ("6387 processos", False),
])
def test_menciona(texto, ok):
    assert menciona(Julgado(classe="ADI", numero="6387"), texto) is ok


def test_mesma_obra_exige_titulo_e_autor():
    r = Referencia("", ["COHEN, Julie E."], "What Privacy is For")
    assert mesma_obra(r, {"titulo": "What Privacy Is For", "autores": ["Julie E. Cohen"]})
    assert not mesma_obra(r, {"titulo": "What Privacy Is For", "autores": ["Neil Richards"]})
    assert not mesma_obra(r, {"titulo": "Outro assunto", "autores": ["Julie E. Cohen"]})


def test_ligacoes(ligacoes):
    achadas = {l.obra["id"].rsplit("/", 1)[1] for l in ligacoes if l.tipo == "citada" and l.obra}
    assert achadas == {"W2121966608", "W3022642965", "W3005368505", "W2087420348", "W2925808557"}
    comentam = {l.obra["id"].rsplit("/", 1)[1] for l in ligacoes if l.tipo == "comenta"}
    assert comentam == {"W4395676388", "W3153368619", "W3124544984", "W4317645899"}
    ids = [l.obra["id"] for l in ligacoes if l.obra]
    assert len(ids) == len(set(ids))


def test_abnt():
    assert autor("Tércio Sampaio Ferraz Júnior") == "FERRAZ JÚNIOR, Tércio Sampaio"
    o = {"autores": ["Ana Lima"], "titulo": "PROTEÇÃO DE DADOS E O STF", "revista": "Revista X", "ano": 2020, "doi": "https://doi.org/1", "link": None}
    assert referencia(o, date(2026, 12, 22)) == ("LIMA, Ana. Proteção de dados e o STF. Revista X, 2020. "
                                                "Disponível em: https://doi.org/1. Acesso em: 22 dez. 2026.")


def test_openalex_com_campos_nulos():
    o = converter({"id": "W1", "display_name": None, "authorships": [], "best_oa_location": None,
                   "primary_location": {"source": None}, "abstract_inverted_index": {"b": [1], "a": [0]}})
    assert o["resumo"] == "a b" and o["pdf"] is None and o["titulo"] == ""


def test_comando(tmp_path, capsys):
    s, js = tmp_path / "r.html", tmp_path / "r.json"
    assert main([str(EX / "adi-6387.txt"), "--catalogo", str(EX / "catalogo.json"), "--saida", str(s), "--json", str(js)]) == 0
    assert "ADI 6387" in s.read_text(encoding="utf-8") and json.loads(js.read_text(encoding="utf-8"))["ligacoes"]
    ruim = tmp_path / "x.txt"
    ruim.write_text("nada aqui")
    assert main([str(ruim)]) == 1


def test_foco_reconhece_familia_de_palavras(ligacoes):
    foco = {l.obra["id"].rsplit("/", 1)[1] for l in ligacoes if l.obra and l.foco}
    assert {"W7220372342", "W7117136578", "W7225824089"} <= foco   # algorítmica, consentimento, consumidores
    assert "W7163747054" not in {l.obra["id"].rsplit("/", 1)[1] for l in ligacoes if l.obra}  # trabalho: fora do tema


def test_copia_traz_o_autor_e_pontuacao_certa(julgado):
    from fundamentalis.relatorio import _citacao
    r = next(r for r in julgado.doutrina if r.titulo.startswith("Habeas data"))
    assert _citacao(r).startswith("MENDES, Laura Schertel. Habeas data")
    o = {"autores": ["Ana Lima"], "titulo": "Livre escolha?", "ano": 2020, "link": None}
    assert referencia(o) == "LIMA, Ana. Livre escolha? 2020."
