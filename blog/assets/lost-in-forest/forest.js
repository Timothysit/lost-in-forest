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

/* ============ Forest shapes for the sliding-walk figures ============ */

/** Forest shapes, centred on the origin, lengths in km. Each knows how to draw itself, where a walk leaves it,
    and where to put a walk so that it stays inside. */
const SHAPES = {
  circle() {
    const R = 0.5;
    return {
      longest: 1, longestName: "diameter", noun: "circle",
      presets: [["Radius", 0.5], ["Diameter", 1]],
      viewBox: "-0.78 -0.7 1.56 1.4",
      draw: g => el("circle", { r: R, fill: C.forest, stroke: C.edge, "stroke-width": 0.008 }, g),
      sample: rnd => { const r = R * Math.sqrt(0.97 * rnd()), a = 2 * Math.PI * rnd(); return [r * Math.cos(a), r * Math.sin(a)]; },
      clamp: q => { const r = Math.hypot(...q), m = Math.min(1, (R - 0.004) / r); return [q[0] * m, q[1] * m]; },
      exitT(s, [a, b]) { const p = s[0] * a + s[1] * b, c = s[0] ** 2 + s[1] ** 2 - R * R; return -p + Math.sqrt(p * p - c); },
      gap: p => R - Math.hypot(...p),
      /** A placement of a walk of length L (< longest) that stays inside: a chord through the middle. */
      trap: (L, th) => ({ th, s: [-Math.cos(th) * L / 2, -Math.sin(th) * L / 2] }),
      /** The closest call for a walk at least as long as the longest line: start at the edge, cross the middle. */
      closest: th => ({ th, s: [-Math.cos(th) * (R - 0.002), -Math.sin(th) * (R - 0.002)] }),
    };
  },
  rect(a, b) {
    const A = a / 2, B = b / 2, D = Math.hypot(a, b), diagTh = Math.atan2(b, a);
    return {
      longest: D, longestName: "diagonal", noun: "rectangle",
      presets: [["Long side", a], ["Diagonal", D]],
      viewBox: `${-A - 0.32} ${-B - 0.22} ${a + 0.64} ${b + 0.44}`,
      draw: g => el("rect", { x: -A, y: -B, width: a, height: b, fill: C.forest, stroke: C.edge, "stroke-width": 0.008 }, g),
      sample: rnd => [(2 * rnd() - 1) * (A - 0.01), (2 * rnd() - 1) * (B - 0.01)],
      clamp: q => [Math.max(-A + 0.004, Math.min(A - 0.004, q[0])), Math.max(-B + 0.004, Math.min(B - 0.004, q[1]))],
      exitT(s, u) {   // first time the ray leaves the box [-A, A] x [-B, B]
        let t = Infinity;
        [[A, 0], [B, 1]].forEach(([h, i]) => { if (Math.abs(u[i]) > 1e-12) t = Math.min(t, ((u[i] > 0 ? h : -h) - s[i]) / u[i]); });
        return t;
      },
      gap: p => Math.min(A - Math.abs(p[0]), B - Math.abs(p[1])),
      trap(L, th) {
        const fits = t => Math.abs(Math.cos(t)) * L / 2 < A - 0.005 && Math.abs(Math.sin(t)) * L / 2 < B - 0.005;
        if (!fits(th)) {  // turn to the nearest diagonal direction, where there is the most room
          const c = Math.cos(th) >= 0 ? 1 : -1, d = Math.sin(th) >= 0 ? 1 : -1;
          th = Math.atan2(d * Math.sin(diagTh), c * Math.cos(diagTh));
        }
        return { th, s: [-Math.cos(th) * L / 2, -Math.sin(th) * L / 2] };
      },
      closest(th) {   // start in a corner and head for the opposite one
        const c = Math.cos(th) >= 0 ? 1 : -1, d = Math.sin(th) >= 0 ? 1 : -1;
        return { th: Math.atan2(d * b, c * a), s: [-c * (A - 0.002), -d * (B - 0.002)] };
      },
    };
  },
};

/* ============ Sliding straight walks (round forest, small rectangle) ============
   Markup: _includes/lost-in-forest/fig-slide.html. Two panels show the same straight walk start and heading with two
   walk lengths. It plays by itself; press on a walk in either panel to drag its start, let go and it glides back. */
const SLIDES = {
  circle: {
    F: () => SHAPES.circle(),
    walks: [[0.5, "Walk <b>0.5 km</b> <span>(the radius)</span>"], [1, "Walk <b>1 km</b> <span>(the diameter)</span>"]],
    // [seconds to get here, x, y, heading in degrees (0 = east, positive = clockwise on screen)]
    keys: [[0, 0, 0, 0], [1.4, 0, 0, 0], [1.6, 0.22, -0.1, 0], [1.8, -0.2, 0.14, 0], [1.6, -0.5, 0, 0], [1.4, -0.5, 0, 0],
           [1.8, -0.5, 0, 45], [3.0, -0.5, 0, -45], [1.8, -0.5, 0, 0], [0.8, -0.5, 0, 0], [1.8, 0, 0, 0]],
    closest: 5,
  },
  rect: {
    F: () => SHAPES.rect(1.5, 1),
    walks: [[1.5, "Walk <b>1.5 km</b> <span>(the long side)</span>"], [Math.hypot(1.5, 1), "Walk <b>1.8 km</b> <span>(the diagonal)</span>"]],
    keys: (() => { const d = -Math.atan2(1, 1.5) * 180 / Math.PI;
      return [[0, 0, 0, 0], [1.4, 0, 0, 0], [1.6, 0.3, -0.2, 0], [2.0, -0.2, 0.15, d], [1.6, -0.75, 0.5, d], [1.6, -0.75, 0.5, d],
              [1.8, -0.75, 0.5, d + 20], [3.0, -0.75, 0.5, d - 20], [1.8, -0.75, 0.5, d], [0.8, -0.75, 0.5, d], [2.0, 0, 0, 0]]; })(),
    closest: 5,
  },
};

document.querySelectorAll(".slidefig").forEach(fig => {
  const cfg = SLIDES[fig.dataset.shape], F = cfg.F(), KEYS = cfg.keys;
  const times = []; KEYS.reduce((t, k, i) => (times[i] = t + k[0]), 0);
  const TOTAL = times[times.length - 1];
  const ease = x => x * x * (3 - 2 * x);
  function pose(c) {
    let i = 1; while (i < KEYS.length - 1 && c > times[i]) i++;
    const A = KEYS[i - 1], B = KEYS[i], f = ease(Math.min(1, Math.max(0, (c - times[i - 1]) / (B[0] || 1))));
    const lerp = j => A[j] + (B[j] - A[j]) * f, deg = lerp(3) * Math.PI / 180;
    return { s: [lerp(1), lerp(2)], u: [Math.cos(deg), Math.sin(deg)] };
  }
  // the view: the forest plus everywhere the longer walk reaches during the loop
  const Lmax = Math.max(...cfg.walks.map(w => w[0]));
  let box = [Infinity, Infinity, -Infinity, -Infinity];
  const grow = ([x, y]) => { box = [Math.min(box[0], x), Math.min(box[1], y), Math.max(box[2], x), Math.max(box[3], y)]; };
  for (let c = 0; c <= TOTAL; c += 0.05) { const q = pose(c); grow(q.s); grow([q.s[0] + Lmax * q.u[0], q.s[1] + Lmax * q.u[1]]); }
  [[9, 0], [-9, 0], [0, 9], [0, -9]].forEach(q => grow(F.clamp(q)));   // the forest's own extent
  const M = 0.12, Z = (box[2] - box[0] + 2 * M) / 2.14;   // drawing scale: 1 for the round forest
  const viewBox = `${box[0] - M} ${box[1] - M} ${box[2] - box[0] + 2 * M} ${box[3] - box[1] + 2 * M}`;

  const panels = [...fig.querySelectorAll(".ca-col")].map((col, k) => {
    const svg = col.querySelector("svg"), [L, head] = cfg.walks[k];
    col.querySelector(".ca-head").innerHTML = head;
    svg.setAttribute("viewBox", viewBox);
    F.draw(svg).setAttribute("stroke-width", 0.008 * Z);
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const deco = el("g", { opacity: 0.5 }, svg);
    for (let i = 0, n = Math.round(70 * F.longest); i < n; i++) {
      const [x, y] = F.sample(rnd);
      el("path", { d: `M${x},${y - 0.012} l0.01,0.018 h-0.02 Z`, fill: "#A9C6A2" }, deco);
    }
    return { L, svg, live: el("g", {}, svg), verdict: col.querySelector('[data-role="verdict"]') };
  });
  // q: unit offset from the anchor point; the text grows away from the anchor in that direction
  const label = (g, x, y, text, color, q = [0, -1]) =>
    el("text", { transform: `translate(${x},${y}) scale(${0.0045 * Z})`, "text-anchor": q[0] > 0.3 ? "start" : q[0] < -0.3 ? "end" : "middle",
                 style: `fill:${color};font-weight:700;font-size:12px` }, g).textContent = text;

  function draw(P, { s, u }) {
    const g = P.live; g.innerHTML = "";
    const te = F.exitT(s, u), out = te <= P.L + 1e-9, spare = P.L - te;
    const at = t => [s[0] + t * u[0], s[1] + t * u[1]], e = at(P.L), x = at(Math.min(te, P.L));
    const col = out ? C.escape : C.fail, [ux, uy] = u, k = ux >= 0 ? 1 : -1, q = [k * uy, -k * ux];
    el("line", { x1: s[0], y1: s[1], x2: x[0], y2: x[1], stroke: col, "stroke-width": 0.016 * Z, "stroke-linecap": "round" }, g);
    if (out && spare > 0.004)   // the part of the walk that is already outside the forest
      el("line", { x1: x[0], y1: x[1], x2: e[0], y2: e[1], stroke: col, "stroke-opacity": 0.55, "stroke-width": 0.012 * Z, "stroke-dasharray": `${0.022 * Z} ${0.016 * Z}` }, g);
    const h = 0.03 * Z, w = 0.024 * Z, tip = [e[0] + h * ux, e[1] + h * uy], bk = [e[0] - h / 2 * ux, e[1] - h / 2 * uy];
    el("path", { d: `M${tip} L${bk[0] - w * uy},${bk[1] + w * ux} L${bk[0] + w * uy},${bk[1] - w * ux} Z`,
                 fill: col, "fill-opacity": out && spare > 0.004 ? 0.6 : 1 }, g);
    el("circle", { cx: s[0], cy: s[1], r: 0.022 * Z, fill: "#fff", stroke: C.ink, "stroke-width": 0.008 * Z }, g);
    if (out) {
      el("circle", { cx: x[0], cy: x[1], r: 0.04 * Z, fill: "none", stroke: C.escape, "stroke-width": 0.008 * Z }, g);
      label(g, x[0] + 0.085 * Z * q[0], x[1] + (0.085 * q[1] + 0.016) * Z, "out!", C.escape, q);
    } else {
      label(g, e[0] + 0.07 * Z * q[0], e[1] + (0.07 * q[1] + 0.016) * Z, "still lost", C.fail, q);
    }
    P.verdict.className = "verdict " + (out ? "ok" : "no");
    P.verdict.textContent = out ? (spare > 0.004 ? `Gets out, with ${spare.toFixed(2)} km to spare` : "Gets out, only just: it ends on the edge")
                                : `Still lost, ${F.gap(e).toFixed(2)} km from the edge`;
  }

  let clock = 0, last = null, visible = false, raf = null;
  let drag = null, back = null, cur = pose(0);          // drag: {id, grab}; back: {from, t0}
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const angle = u => Math.atan2(u[1], u[0]);
  const show = q => { cur = q; panels.forEach(P => draw(P, q)); };
  function frame(now) {
    const dt = last == null ? 0 : Math.min(0.25, (now - last) / 1000); last = now;
    if (!drag) {
      if (!reduce) clock += dt;
      let q = reduce ? cur : pose(clock % TOTAL);
      if (back) {                                       // glide from where the reader let go back into the loop
        const f = Math.min(1, (now - back.t0) / 700), e = ease(f), A = back.from;
        let da = angle(q.u) - angle(A.u); da = Math.atan2(Math.sin(da), Math.cos(da));
        const th = angle(A.u) + da * e;
        q = { s: [A.s[0] + (q.s[0] - A.s[0]) * e, A.s[1] + (q.s[1] - A.s[1]) * e], u: [Math.cos(th), Math.sin(th)] };
        if (f >= 1) back = null;
      }
      if (!reduce || back) show(q);
    }
    raf = visible && (!reduce || back) ? requestAnimationFrame(frame) : null;
  }
  const kick = () => { if (!raf && visible) { last = null; raf = requestAnimationFrame(frame); } };

  const toKm = (svg, e) => { const m = svg.getScreenCTM().inverse(); return [m.a * e.clientX + m.c * e.clientY + m.e, m.b * e.clientX + m.d * e.clientY + m.f]; };
  const nearWalk = (P, x) => {                          // distance from x to the drawn walk, in km
    const { s, u } = cur, t = Math.max(0, Math.min(P.L, (x[0] - s[0]) * u[0] + (x[1] - s[1]) * u[1]));
    return Math.hypot(x[0] - s[0] - t * u[0], x[1] - s[1] - t * u[1]);
  };
  panels.forEach(P => {
    const svg = P.svg;
    svg.style.touchAction = "pan-y";
    svg.addEventListener("pointermove", e => {
      const x = toKm(svg, e);
      if (drag && drag.id === e.pointerId) show({ s: F.clamp([x[0] - drag.grab[0], x[1] - drag.grab[1]]), u: cur.u });
      else svg.style.cursor = nearWalk(P, x) < 0.06 * Z ? "grab" : "";
    });
    svg.addEventListener("pointerdown", e => {
      const x = toKm(svg, e);
      if (nearWalk(P, x) >= 0.06 * Z) return;
      e.preventDefault();
      drag = { id: e.pointerId, grab: [x[0] - cur.s[0], x[1] - cur.s[1]] }; back = null;
      try { svg.setPointerCapture(e.pointerId); } catch (_) { /* keep dragging without capture */ }
      svg.style.cursor = "grabbing";
    });
    const release = e => {
      if (!drag || drag.id !== e.pointerId) return;
      drag = null; svg.style.cursor = "";
      back = { from: cur, t0: performance.now() }; kick();
    };
    svg.addEventListener("pointerup", release);
    svg.addEventListener("pointercancel", release);
  });

  show(reduce ? pose(times[cfg.closest]) : pose(0));    // no motion: the closest call, still draggable
  new IntersectionObserver(es => es.forEach(e => { visible = e.isIntersecting; if (visible) kick(); }), { threshold: 0.35 }).observe(fig);
});

/* ============ V walks in a long rectangle ============ */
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
    const s = 84, y0 = 150;            // 1 km = 84 px; the forest is a 1 x 4 km rectangle, lower edge at y0
    el("rect", { x: 4, y: y0 - s, width: 4 * s, height: s, fill: C.forest, stroke: C.edge, "stroke-width": 1.5 }, strip);
    el("text", { x: 4 + 2 * s, y: y0 - s - 8, "text-anchor": "middle" }, strip).textContent = "4 km";
    el("text", { x: 4 + 4 * s + 6, y: y0 - s / 2 + 4 }, strip).textContent = "1 km";
    let Q = rot(P, -theta * Math.PI / 180);
    const minY = Math.min(...Q.map(p => p[1])), xs = Q.map(p => p[0]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
    Q = Q.map(([x, y]) => [4 + 2 * s + s * (x - cx), y0 - s * (y - minY)]);
    const col = ok ? C.escape : C.fail;
    el("polyline", { points: pts(Q), fill: "none", stroke: col, "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" }, strip);
    el("circle", { cx: Q[0][0], cy: Q[0][1], r: 4.5, fill: col }, strip);
    const reach = spanAt(P, theta);
    el("text", { x: 354, y: 218, "text-anchor": "end" }, strip).textContent =
      `reach across the forest: ${reach.toFixed(2)} km`;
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
    el("text", { x: (m.l + W - m.r) / 2, y: H - 2, "text-anchor": "middle" }, chart).textContent = "which way you were facing";
    el("text", { x: 10, y: m.t - 2 }, chart).textContent = "reach across the forest (km)";
    el("line", { x1: m.l, x2: W - m.r, y1: Y(1), y2: Y(1), stroke: C.edge, "stroke-width": 1.5, "stroke-dasharray": "5 4" }, chart);
    el("text", { x: W - m.r, y: Y(1) - 6, "text-anchor": "end", fill: C.edge }, chart).textContent = "forest width";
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
      tip.textContent = `${d}°  ·  reach ${spanAt(P, d).toFixed(3)} km`;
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
    v.textContent = ok ? `Always gets out (shortest reach ${w.toFixed(2)} km)` : `Can get stuck (shortest reach ${w.toFixed(2)} km)`;
    drawStrip(P, theta, spanAt(P, theta) >= 1 - 1e-9);
    drawChart(P, theta, curve);
  }
  len.oninput = apex.oninput = rotI.oninput = update;
  update();
})();

/* ============ Diagonal vs V as the rectangle gets longer ============ */
(() => {
  const rectSvg = document.getElementById("rc-rect");
  if (!rectSvg) return;
  const chart = document.getElementById("rc-chart"), tip = document.getElementById("rc-tip"), lenI = document.getElementById("rc-len");
  const DIAG = css("--rc-diag"), V = 4 / Math.sqrt(3), ZETA = 2.27829164;
  const diag = r => Math.hypot(1, r), cross = Math.sqrt(V * V - 1);   // the V wins once the forest is longer than this

  // chart geometry
  const m = { l: 40, r: 14, t: 16, b: 34 }, W = 360, H = 230, x0 = 1.2, x1 = 4, y0 = 1.4, y1 = 3.2;
  const X = r => m.l + (r - x0) / (x1 - x0) * (W - m.l - m.r), Y = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
  const R = Array.from({ length: 141 }, (_, i) => x0 + i * (x1 - x0) / 140);

  function drawRect(r) {
    rectSvg.innerHTML = "";
    const s = 82, w = r * s, ox = (360 - w) / 2, oy = 70;                   // 1 km = 82 px
    el("rect", { x: ox, y: oy, width: w, height: s, fill: C.forest, stroke: C.edge, "stroke-width": 1.5 }, rectSvg);
    el("text", { x: 180, y: oy - 8, "text-anchor": "middle" }, rectSvg).textContent = `${r.toFixed(2)} km`;
    el("text", { x: ox - 6, y: oy + s / 2 + 4, "text-anchor": "end" }, rectSvg).textContent = "1 km";
    const dWins = diag(r) <= V;
    // diagonal, corner to corner
    el("line", { x1: ox, y1: oy + s, x2: ox + w, y2: oy, stroke: DIAG, "stroke-width": dWins ? 3.5 : 2, "stroke-opacity": dWins ? 1 : 0.55, "stroke-linecap": "round" }, rectSvg);
    // equilateral V, apex on the lower edge, arm tips on the upper edge: the tightest way to place it
    const half = V / 4 * s;                                               // half the gap between the arm tips (arm = V/2, tips 60° apart)
    const cx = ox + w / 2;
    el("polyline", { points: `${cx - half},${oy} ${cx},${oy + s} ${cx + half},${oy}`, fill: "none", stroke: C.escape,
                     "stroke-width": dWins ? 2 : 3.5, "stroke-opacity": dWins ? 0.55 : 1, "stroke-linejoin": "round", "stroke-linecap": "round" }, rectSvg);
    const yL = oy + s + 26;
    el("text", { x: 180, y: yL, "text-anchor": "middle" }, rectSvg).innerHTML =
      `<tspan style="fill:${DIAG};font-weight:${dWins ? 700 : 400}">diagonal ${diag(r).toFixed(2)} km</tspan>` +
      `<tspan dx="14" style="fill:${C.escape};font-weight:${dWins ? 400 : 700}">V ${V.toFixed(2)} km</tspan>`;
    const v = document.getElementById("rc-verdict");
    v.textContent = dWins ? "Shorter: walk the diagonal" : "Shorter: walk the V";
    v.style.color = dWins ? DIAG : C.escape; v.style.background = dWins ? "#F6ECDD" : "#E6EFF7";
  }

  function drawChart(r) {
    chart.innerHTML = "";
    const defs = el("defs", {}, chart), cp = el("clipPath", { id: "rc-clip" }, defs);
    el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b }, cp);
    for (const v of [1.5, 2, 2.5, 3]) {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: "grid" }, chart);
      el("text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end" }, chart).textContent = v;
    }
    for (const t of [1.5, 2, 2.5, 3, 3.5, 4]) el("text", { x: X(t), y: H - m.b + 16, "text-anchor": "middle" }, chart).textContent = t;
    el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, class: "axis" }, chart);
    el("text", { x: (m.l + W - m.r) / 2, y: H - 2, "text-anchor": "middle" }, chart).textContent = "length of the forest (km)";
    el("text", { x: 6, y: m.t - 4 }, chart).textContent = "walk needed (km)";
    const g = el("g", { "clip-path": "url(#rc-clip)" }, chart);
    // Zalgaller's curve, for reference
    el("line", { x1: X(x0), x2: X(x1), y1: Y(ZETA), y2: Y(ZETA), stroke: C.edge, "stroke-width": 1.2, "stroke-dasharray": "4 4" }, g);
    el("text", { x: X(x1) - 2, y: Y(ZETA) + 13, "text-anchor": "end", style: `fill:${C.edge}` }, g).textContent = "best possible: Zalgaller's curve, 2.28";
    el("polyline", { points: pts(R.map(t => [X(t), Y(diag(t))])), fill: "none", stroke: DIAG, "stroke-width": 2.2 }, g);
    el("line", { x1: X(x0), x2: X(x1), y1: Y(V), y2: Y(V), stroke: C.escape, "stroke-width": 2.2 }, g);
    el("text", { x: X(1.75) + 8, y: Y(diag(1.75)) + 12, style: `fill:${DIAG};font-weight:600` }, g).textContent = "diagonal";
    el("text", { x: X(x1) - 2, y: Y(V) - 7, "text-anchor": "end", style: `fill:${C.escape};font-weight:600` }, g).textContent = "V";
    // where they cross
    el("line", { x1: X(cross), x2: X(cross), y1: Y(V), y2: H - m.b, stroke: C.ink, "stroke-opacity": 0.3, "stroke-dasharray": "2 3" }, chart);
    el("text", { x: X(cross) + 4, y: H - m.b - 6 }, chart).textContent = `${cross.toFixed(2)} km`;
    // current length
    el("line", { x1: X(r), x2: X(r), y1: m.t, y2: H - m.b, stroke: C.ink, "stroke-opacity": 0.3 }, chart);
    el("circle", { cx: X(r), cy: Y(Math.min(diag(r), y1)), r: 4.5, fill: DIAG, stroke: "#fff", "stroke-width": 2 }, chart);
    el("circle", { cx: X(r), cy: Y(V), r: 4.5, fill: C.escape, stroke: "#fff", "stroke-width": 2 }, chart);
    const hit = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "transparent", style: "cursor:crosshair" }, chart);
    const pick = e => {
      const b = chart.getBoundingClientRect(), px = (e.clientX - b.left) / b.width * W;
      const t = Math.max(x0, Math.min(x1, x0 + (px - m.l) / (W - m.l - m.r) * (x1 - x0)));
      lenI.value = t.toFixed(2); update();
      tip.style.opacity = 1; tip.textContent = `${t.toFixed(2)} km long · diagonal ${diag(t).toFixed(2)} · V ${V.toFixed(2)}`;
      tip.style.left = (e.clientX - b.left + 10) + "px"; tip.style.top = (e.clientY - b.top - 28) + "px";
    };
    hit.addEventListener("pointermove", pick);
    hit.addEventListener("pointerleave", () => tip.style.opacity = 0);
  }

  function update() {
    const r = +lenI.value;
    document.getElementById("rc-len-o").textContent = r.toFixed(2) + " km";
    drawRect(r); drawChart(r);
  }
  lenI.oninput = update;
  update();
})();

/* ============ Overview of solved shapes: click a card to draw its escape walk ============ */
document.querySelectorAll(".overview .ov-click").forEach(card => {
  const toggle = () => { const on = card.classList.toggle("show"); card.setAttribute("aria-pressed", on); };
  card.addEventListener("click", toggle);
  card.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } });
});
