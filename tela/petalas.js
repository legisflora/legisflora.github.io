/* As flores do ipê caem quando a página é rolada.
   Primeiro rolamento: todas se soltam. Depois: novas pétalas descem conforme a rolagem. De volta ao topo: o ipê floresce. */
(() => {
  const svg = document.querySelector(".ipe"), calma = matchMedia("(prefers-reduced-motion: reduce)");
  if (!svg || calma.matches) return;
  const usos = [...svg.querySelectorAll(".flores use")], FLOR = new Path2D(svg.querySelector("#flor").getAttribute("d"));
  const CORES = { a: "#e6b93f", b: "#f1d27a", c: "#b98a26" }, sorte = (a, b) => a + Math.random() * (b - a);
  const flores = usos.map(u => {
    const [x, y, giro, s] = u.getAttribute("transform").match(/-?[\d.]+/g).map(Number);
    return { u, x, y, giro: giro * Math.PI / 180, s, cor: CORES[u.getAttribute("class")] };
  }).filter(f => f.y < 880);                                     // as do chão ficam
  const tela = document.createElement("canvas"), c = tela.getContext("2d");
  tela.className = "petalas"; tela.setAttribute("aria-hidden", "true"); svg.after(tela);

  let L, A, dpr, voando = [], chao = [], espera = [], solto = false, topoDesde = 0, ultimo = 0, quadro = 0;
  let rolagem = scrollY, vento = 0, acumulado = 0, texto = [0, 0];
  const fimDaPagina = () => document.documentElement.scrollHeight - innerHeight;
  function medir() {
    dpr = Math.min(devicePixelRatio || 1, 2); L = document.documentElement.clientWidth; A = innerHeight;
    tela.width = L * dpr; tela.height = A * dpr; tela.style.width = L + "px"; tela.style.height = A + "px";
    const m = document.querySelector("main"), r = m.getBoundingClientRect(), e = parseFloat(getComputedStyle(m).paddingLeft);
    texto = [r.left + e, r.right - e];
  }
  const cheia = () => document.getElementById("saida").childElementCount > 0;

  function petala(x, y, s, cor, giro) {
    const longe = Math.random();                                 // as de longe são menores e mais lentas
    return { x, y, s, cor, giro, longe, queda: 95 + 105 * (1 - longe), lado: -sorte(12, 75), balanco: sorte(14, 46), ritmo: sorte(1.1, 2.4),
      fase: sorte(0, 6.28), volta: sorte(-1.6, 1.6), vira: sorte(1.4, 3.6), idade: 0, pousa: Math.random() < .4, pouso: 3 + 40 * Math.random() ** 2.4, brilho: sorte(.4, .85), opaca: parseFloat(getComputedStyle(svg).opacity) };
  }
  function soltar() {
    if (solto) return;
    solto = true; topoDesde = 0; svg.classList.remove("florescendo"); medir();
    const r = svg.getBoundingClientRect(), k = Math.min(r.width / 1440, r.height / 900);
    // as da ponta vão primeiro; em menos de um segundo não sobra nenhuma
    espera = flores.map(f => ({ f, k, quando: .75 * Math.random() ** 1.3 + .15 * (f.y / 900) })).sort((a, b) => a.quando - b.quando);
    espera.t = 0; acordar();
  }
  function desprender(dt) {
    espera.t += dt * (1 + Math.min(Math.abs(vento) / 500, 3));   // rolar mais rápido solta mais rápido
    const r = svg.getBoundingClientRect(), esq = r.right - (1440 + svg.viewBox.baseVal.x) * (espera[0]?.k || 1), topo = r.bottom - 900 * (espera[0]?.k || 1);
    while (espera.length && espera[0].quando <= espera.t) {
      const { f, k } = espera.shift(); f.u.style.visibility = "hidden";
      let y = topo + f.y * k; if (y < -30) y = -sorte(20, A * .35);   // a página já desceu: entram por cima
      voando.push(petala(esq + f.x * k, y, f.s * Math.max(k, .5), f.cor, f.giro));
    }
  }
  function florescer() {
    solto = false; topoDesde = 0; espera = []; acumulado = 0;
    for (const p of chao) p.some = 1;
    for (const f of flores) { f.u.style.visibility = ""; f.u.style.animationDelay = sorte(0, .9).toFixed(2) + "s"; }
    svg.classList.remove("florescendo"); void svg.getBoundingClientRect(); svg.classList.add("florescendo");
  }

  function desenhar(p, y, giro, achatada, alfa) {
    c.globalAlpha = alfa; c.fillStyle = p.cor;
    c.setTransform(dpr, 0, 0, dpr, p.x * dpr, y * dpr); c.rotate(giro); c.scale(p.s * achatada, p.s); c.fill(FLOR);
  }
  function passo(agora) {
    const dt = Math.min((agora - ultimo) / 1000, .05); ultimo = agora;
    const andou = scrollY - rolagem; rolagem = scrollY;
    vento += ((dt ? andou / dt : 0) - vento) * Math.min(1, dt * 7);
    if (espera.length) desprender(dt);
    if (solto && andou > 0) {                                    // a chuva acompanha a rolagem
      acumulado += Math.min(andou, 400);
      while (acumulado > 55) { acumulado -= 55; if (voando.length < 70 && !espera.length) {
        const f = flores[Math.random() * flores.length | 0]; voando.push(petala(sorte(0, L * 1.12), -sorte(10, A * .25), f.s * sorte(.75, 1.1) * Math.min(1, Math.max(L / 1440, .6)), f.cor, f.giro)); } }
    }
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, tela.width, tela.height);
    const empurra = Math.max(-260, Math.min(vento * .32, 620)), noFim = fimDaPagina() - scrollY < 3, resultado = cheia();
    voando = voando.filter(p => {
      p.idade += dt; const pega = Math.min(1, p.idade / .7), perto = 1 - .6 * p.longe;
      p.fase += dt * p.ritmo;
      p.y += dt * pega * (p.queda * (1 + .28 * Math.sin(p.fase * 2)) + empurra * perto);
      p.x += dt * pega * (p.lado + p.balanco * Math.cos(p.fase) * 1.6);
      p.giro += dt * p.volta * (1 + Math.abs(empurra) / 260);
      // atrás do texto, a pétala fica discreta
      const sobre = p.x > texto[0] - 14 && p.x < (resultado ? texto[1] : texto[0] + 660) + 14 ? (resultado ? .2 : L < 700 ? .5 : .28) : .92;
      p.opaca += (sobre * (1 - .25 * p.longe) - p.opaca) * Math.min(1, dt * 3.2);
      if (noFim && p.y > A - p.pouso) { if (p.pousa) { p.doc = p.y + scrollY; p.achatada = sorte(.45, .95); chao.push(p); return false; } }
      if (p.y > A + 20 || p.x < -30 || p.y < -A * .5) return false;
      const a = Math.cos(p.idade * p.vira + p.fase); desenhar(p, p.y, p.giro, .25 + .75 * Math.abs(a), p.opaca);
      return true;
    });
    chao = chao.filter(p => {                                    // as que pousaram no fim da página
      if (p.some !== undefined && (p.some -= dt * 1.4) <= 0) return false;
      const y = p.doc - scrollY; if (y < A + 12) desenhar(p, y, p.giro, p.achatada, p.brilho * (p.some ?? 1)); return true;
    });
    if (solto && scrollY < 4 && !espera.length) {
      topoDesde += dt;
      if (topoDesde > (soltouParado ? 1.6 : .35) && (!soltouParado || !voando.length)) florescer();
    } else topoDesde = 0;
    if (voando.length || espera.length || Math.abs(vento) > 2 || chao.some(p => p.some !== undefined) || (solto && scrollY < 4)) quadro = requestAnimationFrame(passo);
    else { quadro = 0; vento = 0; }
  }
  function acordar() { if (!quadro) { ultimo = performance.now(); quadro = requestAnimationFrame(passo); } }

  let soltouParado = false;                                      // página que cabe inteira na tela: vale o gesto
  addEventListener("scroll", () => { if (!solto && scrollY > 3) { soltouParado = false; soltar(); } acordar(); }, { passive: true });
  const gesto = () => { if (!solto && fimDaPagina() < 4) { soltouParado = true; soltar(); } };
  addEventListener("wheel", e => { if (e.deltaY > 0) gesto(); }, { passive: true });
  let dedo = 0;
  addEventListener("touchstart", e => { dedo = e.touches[0].clientY; }, { passive: true });
  addEventListener("touchmove", e => { if (dedo - e.touches[0].clientY > 12) gesto(); }, { passive: true });
  addEventListener("resize", () => { medir(); acordar(); });
  new MutationObserver(() => { chao = []; medir(); acordar(); }).observe(document.getElementById("saida"), { childList: true });
  medir();
})();
