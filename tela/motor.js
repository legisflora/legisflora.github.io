/* Motor do Legisflora no navegador. Espelha os módulos Python; tests/ compara os dois. */
const Motor = (() => {
  const M = "A-ZÀ-ÖØ-Þ";
  const SOBRENOME = `[${M}][${M}'’\\-]+(?: (?:[${M}][${M}'’\\-]+))*`;
  const INICIO = new RegExp(`(?:^|(?<=[.)] ))(?=_{4,}\\.|${SOBRENOME}, [${M}]|[${M}]{5,}\\. [${M}])`, "g");
  const AUTOR = new RegExp(`^(${SOBRENOME}), `);
  const semAcento = s => s.normalize("NFKD").replace(/\p{M}/gu, "");
  const VAZIAS = new Set(semAcento(`a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas
    para com sem sob sobre entre e ou que se ao aos à às como mais mas não sua seu suas seus este esta
    isso ser é são foi foram ter tem the of and to in is for on an der die das und la el los las y del
    direito lei art artigo inc nº n p ed vol brasil brasileiro brasileira análise estudo partir`).split(/\s+/));
  const normalizar = s => semAcento(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  const palavras = s => normalizar(s).split(" ").filter(Boolean);
  const radical = p => p.length > 5 && p.endsWith("oes") ? p.slice(0, -3) + "ao"
    : p.length > 4 && p.endsWith("ais") ? p.slice(0, -3) + "al"
    : p.length > 5 && p.endsWith("ores") ? p.slice(0, -2)
    : p.length > 4 && p.endsWith("s") && !p.endsWith("ss") ? p.slice(0, -1) : p;
  const termos = s => palavras(s).filter(p => !VAZIAS.has(p) && p.length > 2 && !/^\d+$/.test(p)).map(radical);
  const aparentados = (a, b) => a === b || (Math.min(a.length, b.length) >= 7 && a.slice(0, 7) === b.slice(0, 7));
  const contar = l => l.reduce((m, t) => m.set(t, (m.get(t) || 0) + 1), new Map());

  /* ---------- referências ---------- */
  function fimDoNome(s) {
    let plenas = 0;
    for (const m of s.matchAll(/\S+/g)) {
      const fim = m.index + m[0].length;
      if (new RegExp(`^[${M}]\\.$`).test(m[0])) { if (plenas) return fim; continue; }
      plenas++;
      if (m[0].endsWith(".")) return fim;
    }
    return s.length;
  }
  function autoresEResto(s) {
    const autores = []; let resto = s, m;
    while ((m = AUTOR.exec(resto))) {
      const apos = resto.slice(m[0].length), pv = apos.indexOf(";"), fim = fimDoNome(apos);
      if (pv >= 0 && pv < fim) { autores.push(`${m[1]}, ${apos.slice(0, pv).trim()}`); resto = apos.slice(pv + 1).trimStart(); continue; }
      let nome = apos.slice(0, fim).trim();
      if (!new RegExp(`(^| )[${M}]\\.$`).test(nome)) nome = nome.replace(/\.+$/, "");
      autores.push(`${m[1]}, ${nome}`);
      return [autores, apos.slice(fim).trim()];
    }
    if (!autores.length && (m = new RegExp(`^([${M}]{5,})\\. `).exec(s))) return [[m[1]], s.slice(m[0].length)];
    return [autores, resto];
  }
  function tituloDe(resto) {
    const m = new RegExp(`^(?:(.+?\\?)(?= In: )|(.+?)(?<!(?:^|[^\\p{L}])(?:art|n))\\.(?= [${M}\\d]|$))`, "u").exec(resto);
    return m ? (m[1] || m[2]).trim() : resto.replace(/^[ .]+|[ .]+$/g, "");
  }
  function anoDe(t) {
    t = t.replace(/https?:\/\/\S+/g, "");
    const m = /\bp\. \d+[\-–]\d+, (1[89]\d\d|20\d\d)\./.exec(t);
    if (m) return +m[1];
    const anos = t.replace(/\bp\. \d[\d\-–]*(?:(?:, | e )\d[\d\-–]*)*/g, " ").match(/\b(1[89]\d\d|20\d\d)\b/g);
    return anos ? +anos[anos.length - 1] : null;
  }
  function separar(campo) {
    campo = (campo || "").replace(/\s+/g, " ").trim();
    const pontos = [...campo.matchAll(INICIO)].map(m => m.index), saida = [];
    let ant = null;
    pontos.forEach((ini, i) => {
      const original = campo.slice(ini, pontos[i + 1]).trim(), r = { original, ano: anoDe(original) };
      let m;
      if (ant && /^_{4,}\. ?_{4,}\. ?/.test(original)) { r.autores = ant.autores; r.titulo = ant.titulo; }
      else if (ant && (m = /^_{4,}\. ?/.exec(original))) { r.autores = ant.autores; r.titulo = tituloDe(original.slice(m[0].length)); }
      else { const [a, resto] = autoresEResto(original); r.autores = a; r.titulo = tituloDe(resto); }
      if (/^\d+$/.test(r.titulo) && r.ano === +r.titulo) r.ano = null;
      saida.push(r); ant = r;
    });
    return saida;
  }

  /* ---------- ficha ---------- */
  const CAMPOS = ["Publicação", "Partes", "Ementa", "Decisão", "Indexação", "Legislação", "Observação",
    "Acórdãos no mesmo sentido", "Tese", "Tema", "Doutrina"];
  const CLASSES = "ADI|ADC|ADO|ADPF|RE|ARE|HC|RHC|MS|MI|Rcl|Pet|Inq|AP|ACO|SL|SS|REsp|AREsp|EREsp";
  function ler(texto) {
    texto = texto.replace(/\r\n/g, "\n").replace(/\u00a0/g, " ");
    const curto = texto.trim().length < 60;                       // só o número, digitado à mão
    const m = new RegExp(`\\b(${CLASSES})\\s*(?:n[º°.]*\\s*)?(\\d[\\d.]*)`, curto ? "i" : "").exec(texto);
    if (!m) throw new Error("Não achei o número do julgado. Escreva como no exemplo: ADI 6387.");
    const classe = CLASSES.split("|").find(c => c.toLowerCase() === m[1].toLowerCase());
    const numero = m[2].replace(/\./g, "");
    const linha = r => (new RegExp(`${r}\\s*:?\\s*([^\\n]+)`).exec(texto) || ["", ""])[1].trim();
    const secoes = {}; let atual = null;
    for (const l of texto.split("\n")) {
      const rot = l.replace(/\s*\(\d+\)\s*$/, "").trim();
      if (CAMPOS.includes(rot)) secoes[atual = rot] = [];
      else if (l.trim().toLowerCase() === "fim do documento") atual = null;
      else if (atual) secoes[atual].push(l.trim());
    }
    const campo = c => (secoes[c] || []).join(" ").trim();
    return {
      classe, numero, nome: `${classe} ${numero}`,
      titulo: curto ? `${classe} ${numero}` : texto.slice(m.index).split("\n", 1)[0].trim(),
      relator: linha("Relator\\(?a?\\)?"), orgao: linha("Órgão julgador"),
      julgamento: (/Julgamento:\s*(\d\d\/\d\d\/\d{4})/.exec(texto) || [])[1] || "",
      publicacao: (/Publicação:\s*(\d\d\/\d\d\/\d{4})/.exec(texto) || [])[1] || "",
      url: (/https:\/\/jurisprudencia\.stf\.jus\.br\/\S+/.exec(texto) || [""])[0],
      ementa: campo("Ementa"), indexacao: campo("Indexação"), doutrina: separar(campo("Doutrina")),
    };
  }

  /* ---------- comparação ---------- */
  function comuns(a, b) {                                        // soma dos blocos iguais (Ratcliff/Obershelp)
    if (!a || !b) return 0;
    let mel = 0, ia = 0, ib = 0, ant = new Array(b.length + 1).fill(0);
    for (let i = 0; i < a.length; i++) {
      const cur = new Array(b.length + 1).fill(0);
      for (let k = 0; k < b.length; k++) if (a[i] === b[k]) {
        cur[k + 1] = ant[k] + 1;
        if (cur[k + 1] > mel) { mel = cur[k + 1]; ia = i - mel + 1; ib = k - mel + 1; }
      }
      ant = cur;
    }
    return mel ? mel + comuns(a.slice(0, ia), b.slice(0, ib)) + comuns(a.slice(ia + mel), b.slice(ib + mel)) : 0;
  }
  function semelhanca(a, b) {
    a = normalizar(a); b = normalizar(b);
    if (!a || !b) return 0;
    const [c, l] = a.length <= b.length ? [a, b] : [b, a];
    if (c.split(" ").length >= 4 && l.startsWith(c + " ")) return 0.95;
    return 2 * comuns(a, b) / (a.length + b.length);
  }
  function mesmaObra(ref, o) {
    if (semelhanca(ref.titulo, o.titulo) < 0.9) return false;
    const todos = new Set(o.autores.flatMap(palavras));
    return ref.autores.some(a => palavras(a.includes(",") ? a.split(",")[0] : a.split(" ").pop())
      .some(p => !["junior", "neto", "filho"].includes(p) && todos.has(p)));
  }
  const comPonto = n => String(+n).replace(/\B(?=(\d{3})+$)/g, ".");
  function menciona(j, texto) {
    const nomes = { ADI: "ADI|a[cç][aã]o direta de inconstitucionalidade", RE: "RE|recurso extraordin[aá]rio",
      REsp: "REsp|recurso especial", ADPF: "ADPF|argui[cç][aã]o de descumprimento de preceito fundamental",
      HC: "HC|habeas corpus" }[j.classe] || j.classe;
    return new RegExp(`\\b(?:${nomes})s?\\s*(?:n[º°.o]*\\s*)?(?:${j.numero}|${comPonto(j.numero).replace(/\./g, "\\.")})(?!\\d|\\.\\d)`, "i").test(texto || "");
  }
  function afinidades(consulta, obras) {
    const docs = obras.map(o => contar(termos(`${o.titulo} ${o.titulo} ${o.resumo || ""}`)));
    const df = new Map(); docs.forEach(d => d.forEach((_, t) => df.set(t, (df.get(t) || 0) + 1)));
    const vet = c => new Map([...c].filter(([t]) => df.has(t)).map(([t, f]) => [t, (1 + Math.log(f)) * Math.log(1 + docs.length / df.get(t))]));
    const norma = v => Math.sqrt([...v.values()].reduce((s, x) => s + x * x, 0)) || 1;
    const vq = vet(contar(termos(consulta))), nq = norma(vq);
    return docs.map(d => {
      const vd = vet(d), c = [...vd].filter(([t]) => vq.has(t)).map(([t, x]) => [t, x * vq.get(t)]).sort((a, b) => b[1] - a[1]);
      return [c.reduce((s, x) => s + x[1], 0) / nq / norma(vd), c.slice(0, 5).map(x => x[0])];
    });
  }

  /* ---------- fontes ---------- */
  function converter(w) {
    const oa = w.best_oa_location || {}, pr = w.primary_location || {}, loc = w.best_oa_location || pr, resumo = [];
    for (const [p, ps] of Object.entries(w.abstract_inverted_index || {})) ps.forEach(i => resumo[i] = p);
    return { id: w.id, doi: w.doi || null, titulo: w.display_name || "", ano: w.publication_year || null,
      autores: (w.authorships || []).map(a => a.author && a.author.display_name).filter(Boolean),
      revista: (pr.source || oa.source || {}).display_name || "", link: loc.landing_page_url || w.doi || w.id,
      pdf: oa.pdf_url || null, licenca: oa.license || null, resumo: resumo.filter(Boolean).join(" ") };
  }
  function consultaDeTitulo(t) {                                 // sem palavras curtas: tribunais trocam "da" por "à"
    const ps = t.replace(/[,|:?]/g, " ").trim().split(/\s+/), fortes = ps.filter(p => p.length > 3);
    return (fortes.length >= 4 ? fortes : ps).join(" ");
  }
  class ErroDeFonte extends Error {}
  class OpenAlex {
    constructor(chave = "", sinal) { this.chave = chave; this.sinal = sinal; this.api = "https://api.openalex.org/works"; }
    async get(p) {
      const q = new URLSearchParams({ ...p, select: "id,doi,display_name,publication_year,type,authorships,best_oa_location,primary_location,abstract_inverted_index" });
      if (this.chave) q.set("api_key", this.chave);
      for (let t = 0; ; t++) {
        let r;
        try { r = await fetch(`${this.api}?${q}`, { signal: this.sinal }); }
        catch (x) { if (x.name === "AbortError") throw x; throw new ErroDeFonte("Não consegui falar com a base de artigos (OpenAlex). Confira a internet; a rede do escritório pode estar bloqueando o acesso."); }
        if (r.ok) { const d = await r.json(), l = d.results.map(converter); l.total = d.meta ? d.meta.count : l.length; return l; }
        if (r.status === 429 && t < 2) { await new Promise(ok => setTimeout(ok, 1500 * (t + 1))); continue; }
        if (r.status === 429) throw new ErroDeFonte("O limite gratuito de buscas de hoje acabou. Tente amanhã ou use uma chave gratuita (veja “Mais opções”).");
        if (r.status === 401 || r.status === 403) throw new ErroDeFonte("A base de artigos recusou o acesso. Se você informou uma chave, confira se ela está certa.");
        throw new ErroDeFonte(`A base de artigos respondeu com erro ${r.status}. Tente de novo em alguns minutos.`);
      }
    }
    porTitulo(t) { return this.get({ filter: "title.search:" + consultaDeTitulo(t), "per-page": 5 }); }
    queMencionam(j) { return this.get({ search: [...new Set([j.numero, comPonto(j.numero)])].map(n => `"${j.classe} ${n}"`).join(" OR "), "per-page": 25 }); }
    porTema(c) { return this.get({ search: c, filter: "language:pt,topics.field.id:33", "per-page": 25 }); }
    pesquisa(c, n) { return this.get({ search: c, filter: "language:pt,topics.field.id:33", "per-page": n }); }
  }
  class Catalogo {
    constructor(obras) { this.obras = obras; }
    async porTitulo() { return this.obras; }
    async queMencionam() { return this.obras.filter(o => (o.origem || []).includes("mencao")); }
    async pesquisa() { return this.obras; }
    async porTema() { return this.obras.filter(o => (o.origem || []).includes("tema")); }
  }

  /* ---------- ligações ---------- */
  const ORDEM = ["citada", "comenta", "indicio", "tema"];
  const semSubtitulo = t => { const p = t.split(":")[0].trim(); return t.includes(":") && p.split(" ").length >= 4 ? p : ""; };
  async function ligar(j, fonte, foco = "", avisar = () => {}, maxTema = 12) {
    const alvo = [...new Set(termos(foco))], ligs = [], vistas = new Set(); let erro = null;
    const noFoco = (...ts) => { const pres = [...new Set(termos(ts.join(" ")))]; return alvo.filter(x => pres.some(y => aparentados(x, y))).length; };
    const tentar = async f => {                                   // guarda o que já achou se a fonte falhar no meio
      if (erro) return [];
      try { return await f(); } catch (x) { if (!(x instanceof ErroDeFonte)) throw x; erro = x.message; return []; }
    };
    for (const ref of j.doutrina) {
      const igual = ligs.find(l => l.referencia.titulo === ref.titulo && l.referencia.autores.join() === ref.autores.join());
      if (igual) igual.motivo += ` Também citada assim: ${ref.original}`;
      else ligs.push({ tipo: "citada", obra: null, referencia: ref, pontos: 0, foco: !!noFoco(ref.titulo), motivo: "Consta do campo Doutrina da ficha do acórdão." });
    }
    let feitas = 0; const total = ligs.length + 2, fila = [...ligs];
    const passo = m => avisar(feitas++ / total, m);
    await Promise.all([0, 1, 2].map(async () => {
      let l;
      while ((l = fila.shift())) {
        const ref = l.referencia;
        passo(`Procurando: ${ref.titulo}`);
        if (ref.titulo.split(/\s+/).length < 2) { l.naoBuscada = true; continue; }
        const serve = o => mesmaObra(ref, o), antes = erro;
        let cand = (await tentar(() => fonte.porTitulo(ref.titulo))).filter(serve);
        const curto = semSubtitulo(ref.titulo);
        if (!cand.length && curto) cand = (await tentar(() => fonte.porTitulo(curto))).filter(serve);
        if (!cand.length && (antes || erro)) l.naoBuscada = true;
        cand.sort((a, b) => (!!b.pdf - !!a.pdf) || semelhanca(ref.titulo, b.titulo) - semelhanca(ref.titulo, a.titulo));
        if ((l.obra = cand[0] || null)) {
          vistas.add(l.obra.id);
          if (ref.ano && l.obra.ano && Math.abs(ref.ano - l.obra.ano) > 1) l.motivo += ` Atenção: o STF cita ${ref.ano}; a versão localizada é de ${l.obra.ano}.`;
        }
      }
    }));
    const nova = (tipo, obra, motivo, n, p = 0) => ({ tipo, obra, motivo, foco: !!n, pontos: p });
    passo(`Procurando quem comenta ${/^(ADI|ADC|ADO|ADPF|Rcl|Pet|ACO|AP|SL|SS)$/.test(j.classe) ? "a" : "o"} ${j.nome}`);
    for (const o of await tentar(() => fonte.queMencionam(j))) {
      if (vistas.has(o.id)) continue; vistas.add(o.id);
      const n = noFoco(o.titulo, o.resumo);
      ligs.push(menciona(j, o.titulo) ? nova("comenta", o, "O título menciona o julgado.", n)
        : menciona(j, o.resumo) ? nova("comenta", o, "O resumo menciona o julgado.", n)
        : nova("indicio", o, "A busca no texto integral apontou o julgado. Abra o trabalho para conferir.", n));
    }
    passo("Procurando trabalhos sobre o mesmo tema");
    const freq = [...contar(termos(j.indexacao || j.ementa))].sort((a, b) => b[1] - a[1]).slice(0, 6).map(x => x[0]).join(" ");
    const obras = [];
    for (const c of [foco.trim(), freq].filter(Boolean)) for (const o of await tentar(() => fonte.porTema(c))) {
      if (vistas.has(o.id)) continue; vistas.add(o.id);
      if (menciona(j, `${o.titulo} . ${o.resumo || ""}`)) ligs.push(nova("comenta", o, "O título ou o resumo menciona o julgado.", noFoco(o.titulo, o.resumo)));
      else obras.push(o);
    }
    const af = afinidades(`${j.ementa} ${j.indexacao}`, obras), temas = [];
    obras.forEach((o, i) => {
      const [p, com] = af[i], n = noFoco(o.titulo, o.resumo);
      if (p > 0.05 || n) temas.push(nova("tema", o, com.length ? `Termos em comum com o julgado: ${com.join(", ")}.` : "Ligado apenas ao foco da pesquisa, não ao julgado.", n, n + p));
    });
    ligs.push(...temas.sort((a, b) => b.pontos - a.pontos).slice(0, maxTema));
    ligs.sort((a, b) => ORDEM.indexOf(a.tipo) - ORDEM.indexOf(b.tipo) || !a.obra - !b.obra || b.foco - a.foco || b.pontos - a.pontos);
    avisar(1, "Pronto");
    return { ligacoes: ligs, erro };
  }

  /* ---------- pesquisa só pelo tema ---------- */
  const CITAVEIS = "REsp|AREsp|EREsp|ADI|ADC|ADO|ADPF|ARE|RE|HC|Rcl";
  function julgadosEm(texto) {                                   // "REsp 1.787.287", "Recurso Especial nº 984.106"
    const re = new RegExp(`(?<![\\p{L}\\d])(?:(${CITAVEIS})|recurso especial)s?\\s*(?:n\\.?\\s?[º°o.]*\\s*)?(\\d{1,3}(?:\\.\\d{3})+|\\d{3,7})(?![\\d])`, "giu");
    const nomes = new Set();
    for (const m of (texto || "").matchAll(re)) {
      const c = m[1] ? CITAVEIS.split("|").find(x => x === m[1]) : "REsp";
      if (c) nomes.add(`${c} ${m[2].replace(/\./g, "")}`);        // sigla exige grafia exata: "re 2020" não é RE
    }
    return [...nomes];
  }
  function consultaDeTema(t) {                                   // vírgula separa expressões: a, b -> "a" "b"
    t = t.replace(/[“”]/g, '"').replace(/[|:?!*()\[\]~^\\]/g, " ").replace(/\s+/g, " ").trim();
    if ((t.match(/"/g) || []).length % 2) t = t.replace(/"/g, "");
    if (!t.includes(",") || t.includes('"')) return t.replace(/,/g, " ").replace(/\s+/g, " ").trim();
    return t.split(",").map(p => p.trim()).filter(Boolean).map(p => p.includes(" ") ? `"${p}"` : p).join(" ");
  }
  function relacionadas(tema, lista) {
    const n = ` ${normalizar(tema)} `, vistos = new Set([n.trim()]), saida = [];
    for (const g of lista) if (g.termos.some(t => n.includes(` ${normalizar(t)} `)))
      for (const r of g.relacionados) if (!vistos.has(normalizar(r))) { vistos.add(normalizar(r)); saida.push(r); }
    return saida.slice(0, 5);
  }
  async function pesquisarTema(tema, fonte, avisar = () => {}, max = 30) {
    const c = consultaDeTema(tema), alvo = [...new Set(termos(tema))]; let erro = null;
    avisar(0.1, "Procurando doutrina sobre o tema");
    const lista = await fonte.pesquisa(`${c} AND (direito OR jurídico OR jurídica)`, 100);
    avisar(0.6, "Procurando julgados mencionados nesses trabalhos");
    let extra = [];
    try { extra = await fonte.pesquisa(`${c} AND (REsp OR "recurso especial")`, 50); }
    catch (x) { if (!(x instanceof ErroDeFonte)) throw x; erro = x.message; }
    const ids = new Set(), chaves = new Set(), unicas = [];
    for (const o of [...lista, ...extra]) {                      // o mesmo artigo aparece em mais de um repositório
      const k = normalizar(o.titulo) + "|" + (o.autores[0] ? palavras(o.autores[0]).pop() : "");
      if (ids.has(o.id) || chaves.has(k)) continue;
      ids.add(o.id); chaves.add(k); unicas.push(o);
    }
    const daLista = new Set(lista.map(o => o.id)), mapa = new Map();
    for (const o of unicas) for (const nome of julgadosEm(`${o.titulo} . ${o.resumo || ""}`))
      mapa.set(nome, [...(mapa.get(nome) || []), o]);
    const cobre = t => { const p = [...new Set(termos(t))]; return alvo.length > 0 && alvo.every(a => p.some(x => aparentados(a, x))); };
    const MOTIVOS = ["O tema aparece no texto completo. Abra para conferir.", "O tema está no resumo.", "O tema está no título."];
    const obras = unicas.filter(o => daLista.has(o.id)).map(o => {
      const pontos = cobre(o.titulo) ? 2 : cobre(`${o.titulo} ${o.resumo || ""}`) ? 1 : 0;
      return { tipo: "tema", obra: o, foco: false, pontos, motivo: MOTIVOS[pontos] };
    }).sort((a, b) => b.pontos - a.pontos).slice(0, max);         // empate mantém a ordem de relevância da base
    avisar(1, "Pronto");
    return { obras, erro, total: lista.total ?? lista.length,
      julgados: [...mapa].map(([nome, obras]) => ({ nome, obras })).sort((a, b) => b.obras.length - a.obras.length).slice(0, 15) };
  }

  /* ---------- ABNT ---------- */
  const MESES = "jan. fev. mar. abr. maio jun. jul. ago. set. out. nov. dez.".split(" ");
  function autorAbnt(nome) {
    const p = nome.split(/\s+/); if (p.length < 2) return nome.toUpperCase();
    const n = /^(júnior|junior|filho|neto|sobrinho|jr\.)$/i.test(p[p.length - 1]) && p.length > 2 ? 2 : 1;
    return `${p.slice(-n).join(" ").toUpperCase()}, ${p.slice(0, -n).map(x => /^(de|da|do|das|dos|e)$/i.test(x) ? x.toLowerCase() : x).join(" ")}`;
  }
  function titulo(t) {
    const l = [...t].filter(c => c.toLowerCase() !== c.toUpperCase());
    if (l.length && l.filter(c => c !== c.toLowerCase()).length / l.length > 0.7) {
      t = t.toLowerCase(); t = t.charAt(0).toUpperCase() + t.slice(1);
      t = t.split(" ").map(p => /^[.,:;()]*(stf|stj|lgpd|cdc|adi)[.,:;()]*$/.test(p) ? p.toUpperCase() : p).join(" ")
        .replace("lei geral de proteção de dados", "Lei Geral de Proteção de Dados");
    }
    return t.split(/\s+/).join(" ").trim().replace(/ :/g, ":").replace(/\.+$/, "");
  }
  function abnt(o, hoje = new Date()) {
    const quem = o.autores.length > 3 ? autorAbnt(o.autores[0]) + " et al." : o.autores.map(autorAbnt).join("; ");
    const t = titulo(o.titulo), fim = [o.revista, o.ano].filter(Boolean).join(", "), link = o.doi || o.link;
    return [quem && quem.replace(/\.+$/, "") + ".", /[?!]$/.test(t) ? t : t + ".", fim && fim + ".",
      link && `Disponível em: ${link}. Acesso em: ${hoje.getDate()} ${MESES[hoje.getMonth()]} ${hoje.getFullYear()}.`].filter(Boolean).join(" ");
  }
  const citacao = r => {
    if (!r.original.startsWith("____") || !r.autores.length) return r.original;
    const quem = r.autores.join("; ");
    return quem + (quem.endsWith(".") ? " " : ". ") + r.original.replace(/^_+/, "").replace(/^[. ]+/, "");
  };
  return { ler, separar, ligar, menciona, mesmaObra, abnt, titulo, citacao, consultaDeTitulo, julgadosEm, consultaDeTema, relacionadas, pesquisarTema, semAcento, OpenAlex, Catalogo, ORDEM };
})();
if (typeof module !== "undefined") module.exports = Motor;
