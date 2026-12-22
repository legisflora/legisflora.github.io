"""Fontes de doutrina: OpenAlex (internet) e catálogo local (JSON)."""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.openalex.org/works"
CAMPOS = "id,doi,display_name,publication_year,type,authorships,best_oa_location,primary_location,abstract_inverted_index"


def consulta_de_titulo(titulo):
    """Sem palavras de até 3 letras: a base exige todas, e os tribunais trocam "da" por "à"."""
    palavras = re.sub(r"[,|:?]", " ", titulo).split()
    fortes = [p for p in palavras if len(p) > 3]
    return " ".join(fortes if len(fortes) >= 4 else palavras)


class ErroDeFonte(RuntimeError):
    pass


def _resumo(indice):
    if not indice:
        return ""
    return " ".join(p for _, p in sorted((i, p) for p, ps in indice.items() for i in ps))


def converter(w):
    """Registro do OpenAlex -> obra no formato do Fundamentalis."""
    oa, pr = w.get("best_oa_location") or {}, w.get("primary_location") or {}
    local = oa or pr
    return {
        "id": w.get("id"), "doi": w.get("doi"), "titulo": w.get("display_name") or "",
        "ano": w.get("publication_year"), "tipo": w.get("type") or "",
        "autores": [a["author"]["display_name"] for a in w.get("authorships", []) if a.get("author")],
        "revista": ((pr.get("source") or oa.get("source") or {}) or {}).get("display_name") or "",
        "link": local.get("landing_page_url") or w.get("doi") or w.get("id"),
        "pdf": oa.get("pdf_url"), "licenca": oa.get("license"),
        "resumo": _resumo(w.get("abstract_inverted_index")),
    }


class OpenAlex:
    """Cliente mínimo. A chave gratuita vai na variável de ambiente OPENALEX_API_KEY."""

    def __init__(self, chave=None, pausa=0.15):
        self.chave, self.pausa = chave or os.environ.get("OPENALEX_API_KEY"), pausa

    def _get(self, **params):
        if self.chave:
            params["api_key"] = self.chave
        url = API + "?" + urllib.parse.urlencode({**params, "select": CAMPOS})
        req = urllib.request.Request(url, headers={"User-Agent": "fundamentalis/0.1"})
        for tentativa in range(3):
            try:
                time.sleep(self.pausa)
                with urllib.request.urlopen(req, timeout=30) as r:
                    return [converter(w) for w in json.load(r)["results"]]
            except urllib.error.HTTPError as e:
                if e.code == 429 and tentativa < 2:
                    time.sleep(2 ** (tentativa + 1))
                    continue
                dica = " Defina OPENALEX_API_KEY (chave gratuita em openalex.org)." if e.code in (401, 403, 429) else ""
                raise ErroDeFonte(f"OpenAlex respondeu com erro {e.code}.{dica}") from None
            except urllib.error.URLError as e:
                raise ErroDeFonte(f"Sem acesso ao OpenAlex: {e.reason}") from None

    def por_titulo(self, titulo):
        limpo = consulta_de_titulo(titulo)
        return self._get(filter=f"title.search:{limpo}", **{"per-page": 5})

    def que_mencionam(self, julgado):
        com_ponto = f"{int(julgado.numero):,}".replace(",", ".")
        busca = " OR ".join(dict.fromkeys(f'"{julgado.classe} {n}"' for n in (julgado.numero, com_ponto)))
        return self._get(search=busca, **{"per-page": 25})

    def por_tema(self, consulta):
        # 33 = Ciências Sociais, onde o OpenAlex classifica o Direito
        return self._get(search=consulta, filter="language:pt,topics.field.id:33", **{"per-page": 25})


class Catalogo:
    """Catálogo em arquivo JSON: funciona sem internet e serve aos testes."""

    def __init__(self, caminho):
        with open(caminho, encoding="utf-8") as f:
            self.obras = json.load(f)["obras"]

    def por_titulo(self, titulo):
        return self.obras

    def que_mencionam(self, julgado):
        return [o for o in self.obras if "mencao" in o.get("origem", [])]

    def por_tema(self, consulta):
        return [o for o in self.obras if "tema" in o.get("origem", [])]
