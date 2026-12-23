/* O ipê perde as flores quando o leitor chega às fontes. O desenho e a
   animação compartilham o mesmo painel e as mesmas coordenadas do SVG. */
(() => {
  const svg = document.querySelector(".ipe");
  const calma = matchMedia("(prefers-reduced-motion: reduce)");
  if (!svg || calma.matches || !("IntersectionObserver" in window)) return;

  const tela = document.createElement("canvas"), c = tela.getContext("2d");
  const flor = new Path2D(svg.querySelector("#flor").getAttribute("d"));
  const usos = [...svg.querySelectorAll(".flores use")].filter(u => u.transform.baseVal.getItem(0).matrix.f < 880);
  const sorte = (a, b) => a + Math.random() * (b - a);
  tela.className = "petalas";
  svg.after(tela);

  let quadro, inicio, anterior, largura, altura, dpr, rolagem, vento, petalas;
  function restaurar() {
    cancelAnimationFrame(quadro);
    c.clearRect(0, 0, tela.width, tela.height);
    for (const u of usos) u.style.visibility = "";
  }
  function soltar() {
    if (calma.matches) return;
    svg.classList.remove("florescendo");
    largura = svg.clientWidth;
    altura = svg.clientHeight;
    dpr = Math.min(devicePixelRatio || 1, 2);
    tela.width = largura * dpr;
    tela.height = altura * dpr;
    rolagem = scrollY; vento = 0;
    petalas = usos.map(u => {
      const m = u.getCTM();
      return { u, x: m.e, y: m.f, escala: Math.hypot(m.a, m.b), giro: Math.atan2(m.b, m.a),
        cor: getComputedStyle(u).fill, atraso: sorte(.15, 1.55), fase: sorte(0, Math.PI * 2),
        ritmo: sorte(1, 2.8), balanco: sorte(12, 44), volta: sorte(-1.8, 1.8),
        velocidade: sorte(.17, .36) * altura };
    });
    inicio = anterior = performance.now();
    quadro = requestAnimationFrame(passo);
  }
  function passo(agora) {
    const dt = Math.min(.05, (agora - anterior) / 1000);
    anterior = agora;
    vento += (Math.max(-40, Math.min(40, scrollY - rolagem)) - vento) * dt * 6;
    rolagem = scrollY;
    c.clearRect(0, 0, tela.width, tela.height);
    petalas = petalas.filter(p => {
      const t = (agora - inicio) / 1000 - p.atraso;
      if (t < 0) return true;
      p.u.style.visibility = "hidden";
      const queda = Math.min(t * 2, 1);
      p.y += dt * p.velocidade * queda * (1 + .2 * Math.sin(t * 2 + p.fase));
      if (p.y > altura + 12) return false;
      p.x += dt * (Math.cos(t * p.ritmo + p.fase) * p.balanco + vento * 4);
      const s = dpr * p.escala;
      c.save();
      c.translate(p.x * dpr, p.y * dpr);
      c.rotate(p.giro + t * p.volta);
      c.scale(s * (1 - queda * .65 * Math.abs(Math.sin(t * p.ritmo))), s);
      c.fillStyle = p.cor; c.fill(flor);
      c.restore();
      return true;
    });
    if (petalas.length) quadro = requestAnimationFrame(passo);
    else {
      for (const u of usos) u.style.animationDelay = sorte(0, .8) + "s";
      svg.classList.add("florescendo"); restaurar();
    }
  }
  let iniciou = false;
  new IntersectionObserver(([entrada]) => {
    if (!entrada.isIntersecting) {
      iniciou = false; restaurar();
    } else if (!iniciou && entrada.intersectionRatio >= .4) {
      iniciou = true; soltar();
    }
  }, {threshold:[0, .4]}).observe(svg);
  calma.addEventListener("change", restaurar);
  addEventListener("resize", () => {
    if (largura !== svg.clientWidth || altura !== svg.clientHeight) restaurar();
  });
})();
