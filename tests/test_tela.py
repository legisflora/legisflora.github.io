"""A tela (JavaScript) e o programa (Python) têm de dar o mesmo resultado."""
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from fundamentalis.abnt import referencia
from fundamentalis.ficha import ler
from fundamentalis.fontes import Catalogo, consulta_de_titulo
from fundamentalis.ligar import ligar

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
    assert (RAIZ / "fundamentalis.html").read_text(encoding="utf-8") == montar(), "rode: python3 tela/montar.py"
