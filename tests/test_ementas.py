"""Ementas do STJ: preparação dos dados e leitura pela página."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "dados"))
from ler_stj import abrir
from montar_stj import estados, gaveta, montar, nome, palavras, paragrafos, publicacao

EMENTA = ("DIREITO DO CONSUMIDOR. VÍCIO OCULTO. VIDA ÚTIL DO PRODUTO.\nCRITÉRIO LEGAL.\n1. O prazo de garantia não se confunde com o prazo\n"
          " previsto no art. 26 do CDC, segundo a Súmula n.\n7. do tribunal local.\n2. Recurso especial não provido.")
REG = {"id": "1", "numeroProcesso": "984106", "siglaClasse": "REsp\n", "nomeOrgaoJulgador": "QUARTA TURMA", "ministroRelator": "LUIS FELIPE SALOMÃO",
       "dataPublicacao": "DJE        DATA:20/11/2012\nRSTJ       VOL.:00229", "ementa": EMENTA, "dataDecisao": "20121004", "notas": "Veja os <<EDcl no REsp 984106>>-SC, que foram\n acolhidos."}
OUTRO = {"id": "2", "siglaClasse": "AgInt no REsp", "ementa": "x", "jurisprudenciaCitada": "STJ - <<RESP\n984106>>-SC, <<AREsp 984107>>-SP"}


def test_leitura_tolera_defeitos_do_arquivo():
    assert abrir('[{"a":1}\n{"b":2}]') == [{"a": 1}, {"b": 2}] and abrir('[{"a":1}\n} ]') == [{"a": 1}]


def test_paragrafos_nao_quebram_em_numero_de_sumula():
    p = paragrafos(EMENTA)
    assert [x[:9] for x in p] == ["DIREITO D", "1. O praz", "2. Recurs"] and p[1].endswith("a Súmula n. 7. do tribunal local.")
    assert paragrafos("DIREITO CIVIL.\nI. CASO EM EXAME\n1. Recurso especial.") == ["DIREITO CIVIL.", "I. CASO EM EXAME", "1. Recurso especial."]


def test_itens_colados_sao_separados():
    assert paragrafos("DIREITO CIVIL. RECURSO PROVIDO.1. O exercício. Lei 8.078.2. No caso.3. Provido.") == \
        ["DIREITO CIVIL. RECURSO PROVIDO.", "1. O exercício. Lei 8.078.2. No caso.3. Provido."]
    assert paragrafos("RECURSO PROVIDO.1. O caso.2. Provido.") == ["RECURSO PROVIDO.", "1. O caso.", "2. Provido."]


def test_campos_da_citacao():
    assert nome("LÁZARO GUIMARÃES (DESEMBARGADOR CONVOCADO DO TRF 5ª REGIÃO)") == "Lázaro Guimarães (Desembargador Convocado do TRF 5ª Região)"
    assert publicacao("REPDJE     DATA:04/02/2020\nDJE        DATA:01/01/2020") == "DJe de 01/01/2020"
    assert estados([OUTRO]) == {"984106": "SC"}


JS = r"""
const A=require('./tela/acervo.js'),fs=require('fs'),base=process.argv[1]+'/';
globalThis.fetch=async u=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(u,'utf8'))});
(async()=>{const a=A.criar(base),t=async x=>a.pesquisar(x),r=(await a.porNumero(984106))[0];
console.log(JSON.stringify({p:A.palavras(process.argv[2]),g:A.palavras(process.argv[2]).map(A.gaveta),nota:r.nota,acha:await t('vícios ocultos'),nao:await t('usucapião'),ps:A.paragrafos(r)}))})()
"""


@pytest.mark.skipif(not shutil.which("node"), reason="requer Node.js")
def test_pagina_le_o_que_foi_preparado(tmp_path):
    sobre, _, _ = montar([REG, OUTRO], tmp_path / "d")
    assert sobre["acordaos"] == 1
    js = (RAIZ / "tela/acervo.js").read_text(encoding="utf-8")
    frase = "Ações de obsolescência, vícios ocultos e responsabilidades"
    sys.path.insert(0, str(RAIZ / "tela"))
    from montar import acervo
    (tmp_path / "tela").mkdir()
    (tmp_path / "tela/acervo.js").write_text(acervo(), encoding="utf-8")
    assert "/*PARADAS*/" in js and "/*PARADAS*/" not in acervo()
    r = json.loads(subprocess.run(["node", "-e", JS, str(tmp_path / "d"), frase], cwd=tmp_path, capture_output=True, text=True, check=True, encoding="utf-8").stdout)
    assert r["p"] == palavras(frase) and r["g"] == [gaveta(p) for p in palavras(frase)]
    assert r["acha"] == [984106] and r["nao"] == []
    assert r["nota"] == "Veja os EDcl no REsp 984106-SC, que foram acolhidos."
    assert r["ps"][:-1] == paragrafos(EMENTA)
    assert r["ps"][-1] == "(STJ, REsp 984.106/SC, rel. Min. Luis Felipe Salomão, Quarta Turma, julgado em 04/10/2012, DJe de 20/11/2012.)"
