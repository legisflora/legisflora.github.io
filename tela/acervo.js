/* Ementas do STJ preparadas por dados/montar_stj.py. Lê só os pedaços necessários de docs/dados/. */
const Acervo = (() => {
  const GAVETAS = 1024;
  const PARADAS = new Set(/*PARADAS*/[]);
  const FINS = [["oes", "ao"], ["aes", "ao"], ["ais", "al"], ["eis", "el"], ["res", "r"], ["zes", "z"], ["ns", "m"], ["s", ""]];
  const singular = p => { for (const [f, n] of FINS) if (p.length > 4 && p.endsWith(f)) return p.slice(0, -f.length) + n; return p; };
  const palavras = t => (t.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().match(/[a-z0-9]+/g) || []).filter(p => p.length > 1 && !PARADAS.has(p)).map(singular);
  const gaveta = p => { let h = 0; for (const c of p) h = (h * 31 + c.charCodeAt(0)) % 1000003; return h % GAVETAS; };
  const milhar = n => String(n).replace(/\B(?=(\d{3})+$)/g, ".");
  class Erro extends Error {}

  function criar(base, sinal) {
    const guardado = new Map();
    const pegar = caminho => {
      if (!guardado.has(caminho)) guardado.set(caminho, fetch(base + caminho, { signal: sinal }).then(r => { if (!r.ok) throw new Erro(String(r.status)); return r.json(); })
        .catch(x => { guardado.delete(caminho); throw x.name === "AbortError" ? x : new Erro("Não consegui carregar as ementas do STJ."); }));
      return guardado.get(caminho);
    };
    async function porNumero(n) {
      const l = (await pegar(`j/${String(n % 1000).padStart(3, "0")}.json`))[String(n)] || [];
      return l.map(([relator, orgao, julgamento, publicacao, uf, ementa, nota]) => ({ tribunal: "STJ", nome: `REsp ${n}`, titulo: `REsp ${milhar(n)}${uf && "/" + uf}`, relator, orgao, julgamento, publicacao, uf, ementa, nota }));
    }
    async function numeros(p) {                                  // Map: número -> aparece no cabeçalho da ementa?
      const lista = (await pegar(`i/${String(gaveta(p)).padStart(4, "0")}.json`))[p], m = new Map(); let v = 0;
      if (lista) for (const d of lista.split(" ")) { v += parseInt(d, 36); m.set(v >> 1, v & 1); }
      return m;
    }
    /* Números dos acórdãos que tratam do tema: todas as palavras; na falta, três de cada quatro. */
    async function pesquisar(tema) {
      const ps = palavras(tema), unicas = [...new Set(ps)], pares = [...new Set(ps.slice(1).map((p, i) => `${ps[i]} ${p}`))];
      if (!unicas.length) return [];
      const [soltas, juntas] = await Promise.all([Promise.all(unicas.map(numeros)), Promise.all(pares.map(numeros))]);
      const pontos = new Map();
      for (const m of soltas) for (const [n, topo] of m) { const a = pontos.get(n) || [0, 0]; a[0]++; a[1] += topo * 3; pontos.set(n, a); }
      for (const m of juntas) for (const n of m.keys()) { const a = pontos.get(n); if (a) a[1] += 4; }
      const minimo = [unicas.length, Math.ceil(unicas.length * .75)].find(k => [...pontos.values()].some(a => a[0] >= k));
      return [...pontos].filter(([, a]) => a[0] >= minimo).sort(([n, a], [m, b]) => b[0] - a[0] || b[1] - a[1] || m - n).map(([n]) => n);
    }
    return { porNumero, pesquisar };
  }

  /* (STJ, REsp 984.106/SC, rel. Min. Luis Felipe Salomão, Quarta Turma, julgado em 04/10/2012, DJe de 20/11/2012.) */
  const citar = a => `(${[a.tribunal, a.titulo, a.relator && `rel. Min. ${a.relator}`, a.orgao, a.julgamento && `julgado em ${a.julgamento}`, a.publicacao].filter(Boolean).join(", ")}.)`;
  const paragrafos = a => [...a.ementa.split("\n"), citar(a)];
  return { criar, citar, paragrafos, palavras, gaveta };
})();
if (typeof module !== "undefined") module.exports = Acervo;
