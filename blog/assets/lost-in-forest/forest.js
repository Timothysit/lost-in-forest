/* Interactive figures for the "Lost in a forest" post. Plain JS, no dependencies.
   Each figure only runs if its markup (from _includes/lost-in-forest/) is on the page. */
const NS = "http://www.w3.org/2000/svg";
const css = n => getComputedStyle(document.querySelector(".explainer") || document.documentElement).getPropertyValue(n).trim();
const C = { fail: css("--fail"), escape: css("--escape"), forest: css("--forest"), edge: css("--edge"), ink: css("--ink") };
const el = (tag, attrs = {}, parent) => {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
};
const unit = a => [Math.cos(a), Math.sin(a)];
const rot = (P, a) => P.map(([x, y]) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)]);
const pts = P => P.map(p => p.join(",")).join(" ");
/** Span of point set P measured along direction phi. */
const span = (P, phi) => { const d = P.map(p => p[0] * Math.cos(phi) + p[1] * Math.sin(phi)); return Math.max(...d) - Math.min(...d); };
/** Densify a polyline so every step is at most h long. */
function densify(P, h = 0.004) {
  const out = [P[0]];
  for (let i = 1; i < P.length; i++) {
    const [a, b] = [P[i - 1], P[i]], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / h));
    for (let k = 1; k <= n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
  }
  return out;
}
function seg(id, onChange) {
  const box = document.getElementById(id);
  box.addEventListener("click", e => {
    if (!e.target.dataset.v) return;
    box.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b === e.target));
    onChange(e.target.dataset.v);
  });
}

/* ============ Figure 1: circular forest ============ */
(() => {
  if (!document.getElementById("c-svg")) return;
  const R = 0.5, svg = document.getElementById("c-svg"), pathSvg = document.getElementById("c-path");
  const len = document.getElementById("c-len"), turn = document.getElementById("c-turn");
  let shape = "straight", raf = null;

  const makePath = () => {
    const L = +len.value;
    if (shape === "straight") return [[0, 0], [L, 0]];
    const t = (180 - +turn.value) * Math.PI / 180;          // interior angle at the bend
    return [[0, 0], [L / 2, 0], [L / 2 + L / 2 * Math.cos(Math.PI - t), L / 2 * Math.sin(Math.PI - t)]];
  };
  /** Does the path fit inside the disk? Check by minimal enclosing radius over a few candidate centres. */
  const fits = P => {
    // For these simple paths: fits iff the smallest enclosing circle of the vertices has radius < R.
    const [a, b, c] = P;
    const r2 = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) / 2;
    if (!c) return r2(a, b) < R;
    const d = [r2(a, b), r2(b, c), r2(a, c)], mx = Math.max(...d);
    const sides = [2 * d[0], 2 * d[1], 2 * d[2]].sort((x, y) => x - y);
    const obtuse = sides[0] ** 2 + sides[1] ** 2 <= sides[2] ** 2;
    if (obtuse) return mx < R;
    const [A, B, Cc] = sides, area = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2;
    return A * B * Cc / (4 * area) < R;
  };

  function drawBase() {
    svg.innerHTML = "";
    el("circle", { r: R, fill: C.forest, stroke: C.edge, "stroke-width": 0.006 }, svg);
    return el("g", {}, svg);
  }
  function drawPreview() {
    const P = makePath();
    document.getElementById("c-len-o").textContent = (+len.value).toFixed(2);
    document.getElementById("c-turn-o").textContent = turn.value + "°";
    document.getElementById("c-turn-l").style.opacity = shape === "bent" ? 1 : 0.35;
    const ok = !fits(P), v = document.getElementById("c-verdict");
    v.className = "verdict " + (ok ? "ok" : "no");
    v.textContent = ok ? "Fits nowhere: everyone escapes" : "Fits inside: some walkers stay lost";
    pathSvg.innerHTML = "";
    const xs = P.map(p => p[0]), ys = P.map(p => p[1]);
    const s = 100, ox = 150 - s * (Math.min(...xs) + Math.max(...xs)) / 2, oy = 55 + s * (Math.min(...ys) + Math.max(...ys)) / 2;
    const Q = P.map(([x, y]) => [ox + s * x, oy - s * y]);
    el("line", { x1: 150 - s * R, x2: 150 + s * R, y1: 112, y2: 112, stroke: C.edge, "stroke-width": 1.5 }, pathSvg);
    el("text", { x: 150, y: 106, "text-anchor": "middle" }, pathSvg).textContent = "forest diameter";
    el("polyline", { points: pts(Q), fill: "none", stroke: ok ? C.escape : C.fail, "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" }, pathSvg);
    el("circle", { cx: Q[0][0], cy: Q[0][1], r: 4, fill: ok ? C.escape : C.fail }, pathSvg);
  }
  function run() {
    cancelAnimationFrame(raf);
    const g = drawBase(), P = makePath(), N = 40;
    const walkers = Array.from({ length: N }, () => {
      const r = R * Math.sqrt(Math.random()), t = Math.random() * 2 * Math.PI, o = [r * Math.cos(t), r * Math.sin(t)];
      const D = densify(rot(P, Math.random() * 2 * Math.PI)).map(([x, y]) => [x + o[0], y + o[1]]);
      const k = D.findIndex(([x, y]) => Math.hypot(x, y) > R);
      const line = el("polyline", { fill: "none", "stroke-width": 0.006, stroke: C.ink, "stroke-opacity": 0.5, "stroke-linecap": "round" }, g);
      el("circle", { cx: o[0], cy: o[1], r: 0.006, fill: C.ink }, g);
      return { D: k < 0 ? D : D.slice(0, k + 1), full: D.length, out: k >= 0, line, done: false };
    });
    const t0 = performance.now(), dur = 1600, tally = document.getElementById("c-tally");
    tally.textContent = "…";
    (function frame(now) {
      const f = Math.min(1, (now - t0) / dur);
      let escaped = 0;
      for (const w of walkers) {
        const n = Math.max(1, Math.round(f * w.full));   // everyone walks at the same speed
        const shown = w.D.slice(0, Math.min(n, w.D.length));
        w.line.setAttribute("points", pts(shown));
        if (shown.length === w.D.length && !w.done) {
          w.done = true;
          w.line.setAttribute("stroke", w.out ? C.escape : C.fail);
          w.line.setAttribute("stroke-opacity", w.out ? 0.75 : 1);
          w.line.setAttribute("stroke-width", w.out ? 0.006 : 0.011);
          if (w.out) { const e = w.D[w.D.length - 1]; el("circle", { cx: e[0], cy: e[1], r: 0.011, fill: C.escape, stroke: "#fff", "stroke-width": 0.004 }, g); }
        }
        if (w.done && w.out) escaped++;
      }
      tally.textContent = `${escaped} / ${N}`;
      if (f < 1) raf = requestAnimationFrame(frame);
    })(t0);
  }
  len.oninput = turn.oninput = drawPreview;
  seg("c-shape", v => { shape = v; drawPreview(); });
  document.getElementById("c-go").onclick = run;
  drawBase(); drawPreview(); run();
})();

/* ============ Figure 2: strip forest ============ */
(() => {
  if (!document.getElementById("s-strip")) return;
  const len = document.getElementById("s-len"), apex = document.getElementById("s-apex"), rotI = document.getElementById("s-rot");
  const strip = document.getElementById("s-strip"), chart = document.getElementById("s-chart"), tip = document.getElementById("s-tip");
  const vee = () => {
    const leg = +len.value / 2, a = +apex.value * Math.PI / 180;
    return [unit(Math.PI / 2 + a / 2).map(v => v * leg), [0, 0], unit(Math.PI / 2 - a / 2).map(v => v * leg)];
  };
  const DEG = Array.from({ length: 361 }, (_, i) => i / 2);
  // Rotating the path by theta is the same as measuring its span along direction (90° - theta).
  const spanAt = (P, deg) => span(P, Math.PI / 2 - deg * Math.PI / 180);

  // chart geometry
  const m = { l: 42, r: 12, t: 14, b: 34 }, W = 360, H = 230, yMax = 2.2;
  const X = d => m.l + d / 180 * (W - m.l - m.r), Y = v => H - m.b - v / yMax * (H - m.t - m.b);

  function drawStrip(P, theta, ok) {
    strip.innerHTML = "";
    const s = 110, y0 = 165;           // 1 forest unit = 110 px, lower edge at y0
    el("rect", { x: 0, y: y0 - s, width: 360, height: s, fill: C.forest }, strip);
    for (const y of [y0, y0 - s]) el("line", { x1: 0, x2: 360, y1: y, y2: y, stroke: C.edge, "stroke-width": 1.5 }, strip);
    el("text", { x: 6, y: y0 + 16 }, strip).textContent = "edge";
    el("text", { x: 6, y: y0 - s - 6 }, strip).textContent = "edge (width 1)";
    let Q = rot(P, -theta * Math.PI / 180);
    const minY = Math.min(...Q.map(p => p[1])), xs = Q.map(p => p[0]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
    Q = Q.map(([x, y]) => [180 + s * (x - cx), y0 - s * (y - minY)]);
    const col = ok ? C.escape : C.fail;
    el("polyline", { points: pts(Q), fill: "none", stroke: col, "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" }, strip);
    el("circle", { cx: Q[0][0], cy: Q[0][1], r: 4.5, fill: col }, strip);
    const reach = spanAt(P, theta);
    el("text", { x: 354, y: 218, "text-anchor": "end" }, strip).textContent =
      `span across strip at ${theta}°: ${reach.toFixed(2)}`;
  }

  function drawChart(P, theta, curve) {
    chart.innerHTML = "";
    for (const v of [0, 0.5, 1, 1.5, 2]) {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: "grid" }, chart);
      el("text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end" }, chart).textContent = v;
    }
    for (const d of [0, 30, 60, 90, 120, 150, 180])
      el("text", { x: X(d), y: H - m.b + 16, "text-anchor": "middle" }, chart).textContent = d + "°";
    el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, class: "axis" }, chart);
    el("text", { x: (m.l + W - m.r) / 2, y: H - 2, "text-anchor": "middle" }, chart).textContent = "orientation of the path";
    el("text", { x: 10, y: m.t - 2 }, chart).textContent = "span across strip";
    el("line", { x1: m.l, x2: W - m.r, y1: Y(1), y2: Y(1), stroke: C.edge, "stroke-width": 1.5, "stroke-dasharray": "5 4" }, chart);
    el("text", { x: W - m.r, y: Y(1) - 6, "text-anchor": "end", fill: C.edge }, chart).textContent = "strip width";
    // shade orientations where the path fits (span < 1)
    DEG.forEach((d, i) => { if (curve[i] < 1) el("rect", { x: X(d) - 0.7, y: m.t, width: 1.6, height: H - m.t - m.b, fill: C.fail, opacity: 0.08 }, chart); });
    const ok = Math.min(...curve) >= 1 - 1e-9;
    el("polyline", { points: pts(DEG.map((d, i) => [X(d), Y(curve[i])])), fill: "none", stroke: ok ? C.escape : C.fail, "stroke-width": 2, "stroke-linejoin": "round" }, chart);
    el("line", { x1: X(theta), x2: X(theta), y1: m.t, y2: H - m.b, stroke: C.ink, "stroke-opacity": 0.35 }, chart);
    el("circle", { cx: X(theta), cy: Y(spanAt(P, theta)), r: 4.5, fill: ok ? C.escape : C.fail, stroke: "#fff", "stroke-width": 2 }, chart);
    // hit area for hover / drag
    const hit = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "transparent", style: "cursor:crosshair" }, chart);
    const pick = e => {
      const r = chart.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * W;
      const d = Math.round(Math.max(0, Math.min(180, (px - m.l) / (W - m.l - m.r) * 180)));
      rotI.value = d; update();
      tip.style.opacity = 1;
      tip.textContent = `${d}°  ·  span ${spanAt(P, d).toFixed(3)}`;
      tip.style.left = (e.clientX - r.left + 10) + "px"; tip.style.top = (e.clientY - r.top - 28) + "px";
    };
    hit.addEventListener("pointermove", pick);
    hit.addEventListener("pointerleave", () => tip.style.opacity = 0);
  }

  function update() {
    const P = vee(), theta = +rotI.value, curve = DEG.map(d => spanAt(P, d));
    const w = Math.min(...curve), ok = w >= 1 - 1e-9;
    document.getElementById("s-len-o").textContent = (+len.value).toFixed(2);
    document.getElementById("s-apex-o").textContent = apex.value + "°";
    document.getElementById("s-rot-o").textContent = theta + "°";
    const v = document.getElementById("s-verdict");
    v.className = "verdict " + (ok ? "ok" : "no");
    v.textContent = ok ? `Escapes (narrowest span ${w.toFixed(2)})` : `Can get stuck (narrowest span ${w.toFixed(2)})`;
    drawStrip(P, theta, spanAt(P, theta) >= 1 - 1e-9);
    drawChart(P, theta, curve);
  }
  len.oninput = apex.oninput = rotI.oninput = update;
  update();
})();
