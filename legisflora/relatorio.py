"""Relatório em HTML: um arquivo só, sem dependências, abre em qualquer navegador."""
from html import escape as e

from .abnt import referencia, titulo

SECOES = {
    "citada": ("Citada no acórdão", "O próprio tribunal registra estas obras como doutrina citada."),
    "comenta": ("Comenta o julgado", "O título ou o resumo do trabalho menciona este julgado."),
    "indicio": ("Indício de citação", "A busca no texto integral apontou o julgado. Abra o trabalho e confirme antes de usar."),
    "tema": ("Mesmo tema", "Sem citação conhecida. É sugestão por semelhança de assunto."),
}
CSS = """
:root{--papel:#fff;--tinta:#1c2430;--fraca:#5b6675;--linha:#d9dee5;--cor:#1f4e79;--fundo:#eef3f8}
@media(prefers-color-scheme:dark){:root{--papel:#14181e;--tinta:#e6e9ee;--fraca:#a0aab8;--linha:#313a46;--cor:#8fbce6;--fundo:#1d2530}}
*{box-sizing:border-box}body{margin:0;background:var(--papel);color:var(--tinta);font:17px/1.55 Georgia,'Times New Roman',serif}
main{max-width:820px;margin:auto;padding:40px 20px 80px}h1{font-size:2rem;margin:0 0 4px}
h2{font-size:1.3rem;margin:44px 0 2px;padding-top:14px;border-top:2px solid var(--cor)}
p{margin:6px 0}.fraca,.meta{color:var(--fraca)}.meta,.motivo,nav,label,button,.pdf{font-family:system-ui,sans-serif;font-size:.86rem}
nav{display:flex;flex-wrap:wrap;gap:6px 18px;margin:18px 0}a{color:var(--cor)}
details{margin:14px 0}summary{cursor:pointer;font-family:system-ui,sans-serif;font-size:.9rem}
article{padding:14px 0;border-bottom:1px solid var(--linha)}h3{font-size:1.06rem;margin:0;line-height:1.35}
.foco{background:var(--fundo);padding:1px 7px;border-radius:3px;color:var(--cor);font-weight:600}
.abnt{font-size:.93rem}.motivo{color:var(--fraca)}button{border:1px solid var(--linha);background:none;color:var(--cor);padding:4px 10px;border-radius:4px;cursor:pointer}
body.so .sem-foco,body.sopdf .sem-pdf{display:none}label{margin-right:18px}
"""


def _citacao(r):
    """Troca o "______." inicial pelo autor, para a referência valer sozinha."""
    if r.original.startswith("____") and r.autores:
        quem = "; ".join(r.autores)
        return quem + ("" if quem.endswith(".") else ".") + " " + r.original.lstrip("_").lstrip(". ")
    return r.original


def _url(u):
    """Só links http(s): os metadados vêm de fora."""
    return e(u) if str(u).lower().startswith(("http://", "https://")) else "#"


def _item(l):
    o, r = l.obra, l.referencia
    nome = titulo(o["titulo"]) if o else r.titulo
    autores = "; ".join(o["autores"]) if o else "; ".join(r.autores)
    ano = (r.ano if r else o["ano"]) or ""
    cls = ("" if l.foco else " sem-foco") + ("" if o and o["pdf"] else " sem-pdf")
    h = [f'<article class="{cls.strip()}"><h3>{e(nome)}</h3><p class="meta">{e(autores)}{" · " if autores and ano else ""}{ano}'
         + (' · <span class="foco">no foco</span>' if l.foco else "") + "</p>"]
    if r:
        h.append(f'<p class="abnt">{e(_citacao(r))}</p>')
    if o:
        if not r:
            h.append(f'<p class="abnt">{e(referencia(o))}</p>')
        acesso = [f'<a href="{_url(o["pdf"])}">PDF aberto</a>'] if o["pdf"] else []
        if o["link"]:
            acesso.append(f'<a href="{_url(o["link"])}">Página da obra</a>')
        if o.get("licenca"):
            acesso.append(e(o["licenca"].upper()))
        h.append(f'<p class="pdf">{" · ".join(acesso)}</p>')
    elif r:
        h.append('<p class="pdf fraca">Versão aberta não localizada.</p>')
    texto = _citacao(r) if r else referencia(o)
    h.append(f'<p class="motivo">{e(l.motivo)}</p><button data-t="{e(texto)}">Copiar referência</button></article>')
    return "".join(h)


def html(j, ligacoes, foco="", nota=""):
    grupos = {t: [l for l in ligacoes if l.tipo == t] for t in SECOES}
    nav = "".join(f'<a href="#{t}">{SECOES[t][0]} ({len(g)})</a>' for t, g in grupos.items() if g)
    corpo = "".join(f'<section id="{t}"><h2>{SECOES[t][0]}</h2><p class="fraca">{SECOES[t][1]}</p>'
                    + "".join(map(_item, g)) + "</section>" for t, g in grupos.items() if g)
    meta = " · ".join(x for x in (j.relator, j.orgao, f"julgado em {j.julgamento}" if j.julgamento else "") if x)
    return f"""<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(j.nome)}: doutrina ligada ao julgado</title><style>{CSS}</style><main>
<h1>{e(j.titulo or j.nome)}</h1><p class="meta">{e(meta)}{f' · <a href="{e(j.url)}">ficha no STF</a>' if j.url else ""}</p>
{f'<p>Foco da pesquisa: <b>{e(foco)}</b></p>' if foco else ""}{f'<p class="fraca">{e(nota)}</p>' if nota else ""}
<details><summary>Ementa</summary><p>{e(j.ementa)}</p></details><nav>{nav}</nav>
<p>{'<label><input type="checkbox" data-c="so"> Só o que está no foco</label>' if foco else ""}<label><input type="checkbox" data-c="sopdf"> Só com PDF aberto</label></p>
{corpo}</main><script>
document.querySelectorAll('[data-c]').forEach(c=>c.onchange=()=>document.body.classList.toggle(c.dataset.c,c.checked));
document.querySelectorAll('[data-t]').forEach(b=>b.onclick=async()=>{{let ok=true;try{{await navigator.clipboard.writeText(b.dataset.t)}}catch(x){{
const a=document.createElement('textarea');a.value=b.dataset.t;document.body.append(a);a.select();ok=document.execCommand('copy');a.remove()}}
b.textContent=ok?'Copiada':'Não foi possível copiar';setTimeout(()=>b.textContent='Copiar referência',1800)}});
</script></html>"""
