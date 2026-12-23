"""A tela (JavaScript) e o programa (Python) têm de dar o mesmo resultado."""
import base64
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from legisflora.abnt import referencia
from legisflora.ficha import ler
from legisflora.fontes import Catalogo, consulta_de_titulo
from legisflora.ligar import ligar

RAIZ = Path(__file__).parent.parent
FOCO = "consentimento algoritmo consumidor"
JS = """
const M=require('./tela/motor.js'),fs=require('fs');
const j=M.ler(fs.readFileSync('exemplos/adi-6387.txt','utf8'));
const obras=JSON.parse(fs.readFileSync('exemplos/catalogo.json','utf8')).obras;
M.ligar(j,new M.Catalogo(obras),%r).then(r=>console.log(JSON.stringify({
 doutrina:j.doutrina.map(d=>[d.autores,d.titulo,d.ano,d.original]),
 ligacoes:r.ligacoes.map(l=>[l.tipo,l.obra&&l.obra.id,l.motivo,l.foco,+l.pontos.toFixed(6)]),
 titulos:j.doutrina.map(d=>M.consultaDeTitulo(d.titulo)),
 abnt:obras.map(o=>M.abnt(o,new Date(2026,11,22))),
 curtos:['adi 6387','ADI 6.387','re 1.010.606','REsp 1758799'].map(x=>M.ler(x).nome)})));
""" % FOCO


@pytest.mark.skipif(not shutil.which("node"), reason="requer Node.js")
def test_javascript_igual_ao_python():
    js = json.loads(subprocess.run(["node", "-e", JS], cwd=RAIZ, capture_output=True, text=True, check=True, encoding="utf-8").stdout)
    j, cat = ler((RAIZ / "exemplos/adi-6387.txt").read_text(encoding="utf-8")), Catalogo(RAIZ / "exemplos/catalogo.json")
    assert js["doutrina"] == [[r.autores, r.titulo, r.ano, r.original] for r in j.doutrina]
    chave = lambda l: (l[0], l[1] or "", l[2])
    py = [[l.tipo, l.obra and l.obra["id"], l.motivo, l.foco, round(l.pontos, 6)] for l in ligar(j, cat, FOCO)]
    assert sorted(js["ligacoes"], key=chave) == sorted(py, key=chave)
    assert js["abnt"] == [referencia(o, date(2026, 12, 22)) for o in cat.obras]
    assert js["titulos"] == [consulta_de_titulo(r.titulo) for r in j.doutrina]
    assert js["curtos"] == ["ADI 6387", "ADI 6387", "RE 1010606", "REsp 1758799"]


def test_pagina_publicada_esta_atualizada():
    sys.path.insert(0, str(RAIZ / "tela"))
    from montar import montar
    assert (RAIZ / "docs/index.html").read_text(encoding="utf-8") == montar(), "rode: python3 tela/montar.py"


def test_pesquisa_com_italico_disponivel_offline():
    pagina = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    fonte = (RAIZ / "tela/fontes/InstrumentSerif-Italic-latin.woff2").read_bytes()
    assert "data:font/woff2;base64," + base64.b64encode(fonte).decode() in pagina
    formulario = pagina.split('<form id="f"', 1)[1].split("</form>", 1)[0]
    assert '<label for="foco"' in formulario
    assert "<em>doutrina</em>" in formulario and "<em>jurisprudência</em>" in formulario
    assert formulario.count("obsolescência programada") == 1


def test_galeria_e_acervo_no_html_autonomo():
    pagina = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    arte = (RAIZ / "tela/galeria.webp").read_bytes()
    marca = (RAIZ / "tela/legisflora.svg").read_text(encoding="utf-8")
    sobre = json.loads((RAIZ / "docs/dados/sobre.json").read_text(encoding="utf-8"))
    assert pagina.count("data:image/webp;base64," + base64.b64encode(arte).decode()) == 1
    assert marca in pagina and '<use href="#letras"' in pagina
    galeria = pagina.split('<section class="galeria ', 1)[1].split("</section>", 1)[0]
    assert galeria.count("data-assunto=") == 2 and 'id="caso"' in galeria
    assert f'{sobre["acordaos"]:,}'.replace(",", ".") + " acórdãos" in pagina
    assert sobre["ate"] in pagina


JS_TEMA = r"""
const M=require('./tela/motor.js'),fs=require('fs');
const S=JSON.parse(fs.readFileSync('tela/sinonimos.json','utf8'));
const o=(id,titulo,resumo='',autores=['Ana Lima'])=>({id,titulo,resumo,autores});
const base=[o('1','Obsolescência programada'),o('2','OBSOLESCÊNCIA PROGRAMADA.'),o('3','Consumo','trata da obsolescência programada, REsp 984.106/SC'),o('4','Reparo','Recurso Especial nº 984.106 e REsp n. 1.787.287')];
M.pesquisarTema('obsolescência programada',new M.Catalogo(base)).then(r=>console.log(JSON.stringify({
 em:["REsp 1.787.287/SP e Recurso Especial nº 984.106","ADIs 6.387","re 2020 e em 2019","AREsp 1234567, RE 1.010.606","pré 500"].map(M.julgadosEm),
 q:['a b','obsolescência programada, consumidor','"vida útil" produto','aspas " soltas','x (y) | z?'].map(M.consultaDeTema),
 rel:M.relacionadas('a Obsolescencia Programada em celulares',S), nada:M.relacionadas('usucapião',S),
 ids:r.obras.map(x=>x.obra.id), mot:r.obras.map(x=>x.motivo), jul:r.julgados.map(j=>[j.nome,j.obras.length])})));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="requer Node.js")
def test_pesquisa_por_tema():
    js = json.loads(subprocess.run(["node", "-e", JS_TEMA], cwd=RAIZ, capture_output=True, text=True, check=True, encoding="utf-8").stdout)
    assert js["em"] == [["REsp 1787287", "REsp 984106"], ["ADI 6387"], [], ["AREsp 1234567", "RE 1010606"], []]
    assert js["q"] == ["a b", '"obsolescência programada" consumidor', '"vida útil" produto', "aspas soltas", "x y z"]
    assert "vida útil do produto vício oculto" in js["rel"] and js["nada"] == []
    assert js["ids"] == ["1", "3", "4"]      # o segundo é o mesmo artigo, repetido
    assert js["mot"][0] == "O tema está no título." and js["mot"][1] == "O tema está no resumo."
    assert js["jul"] == [["REsp 984106", 2], ["REsp 1787287", 1]]
