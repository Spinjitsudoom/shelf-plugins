// The Flip Side's effects, shared by the full page (index.html) and the overlay (overlay.html):
// sound made on the spot (nothing downloaded), lightning, flashes, shaking, spores and the title.

export const EFFECTS = ["Storm", "Flip", "Storm then flip"];
export const BLUE = "#9fb6ff", RED = "#ff3030";
export const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
export const rnd = (a, b) => a + Math.random() * (b - a);

// ---------- small DOM helpers (text only, never HTML from data) ----------
export function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") n.className = v; else if (k === "text") n.textContent = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
  }
  n.append(...kids.filter((k) => k != null));
  return n;
}

/** The title in the show's logo style: a big first and last letter, the rest between two lines. */
export function logo(text) {
  const t = (text || "Untitled").toUpperCase(), h = el("div", { class: "logo" });
  h.style.fontSize = Math.max(26, Math.min(64, 760 / Math.max(8, t.length))) + "px";
  if (t.length < 3) { h.textContent = t; return h; }
  h.append(el("span", { class: "big", text: t[0] }), el("span", { class: "mid", text: t.slice(1, -1) }),
           el("span", { class: "big", text: t[t.length - 1] }));
  return h;
}

/**
 * The effects, drawn into a page's own layers: `stage` (shaken), `trees` and `bolts` (SVGs),
 * `flash` and `spores` (full-window layers).
 */
export function createEffects({ stage, trees, bolts, flash: flashLayer, spores: sporeLayer }) {
  let soundOn = true, timers = [];
  let ac, brown;

  // ---------- sound ----------
  function audio() {
    if (!soundOn) return null;
    try {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        const len = ac.sampleRate * 5; brown = ac.createBuffer(1, len, ac.sampleRate);
        const d = brown.getChannelData(0); let last = 0;
        for (let i = 0; i < len; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; }
      }
      if (ac.state === "suspended") ac.resume().catch(() => {});
      return ac;
    } catch { return null; }
  }
  function thunder(vol = 1, delay = 0, dur = 4) {
    const a = audio(); if (!a) return; const t = a.currentTime + delay;
    const src = a.createBufferSource(); src.buffer = brown;
    const lp = a.createBiquadFilter(); lp.type = "lowpass";
    lp.frequency.setValueAtTime(2600, t); lp.frequency.exponentialRampToValueAtTime(320, t + 0.3);
    lp.frequency.exponentialRampToValueAtTime(80, t + dur);
    const g = a.createGain(); g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol * 1.6, t + 0.03);
    g.gain.exponentialRampToValueAtTime(vol * 0.5, t + 0.5);
    g.gain.linearRampToValueAtTime(vol * 0.7, t + 1.1);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(lp).connect(g).connect(a.destination); src.start(t); src.stop(t + dur + 0.1);
  }
  function buzz(dur) {
    const a = audio(); if (!a) return null;
    const o = a.createOscillator(); o.type = "sawtooth"; o.frequency.value = 60;
    const lp = a.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 400;
    const g = a.createGain(); g.gain.value = 0; o.connect(lp).connect(g).connect(a.destination);
    o.start(); o.stop(a.currentTime + dur); return g;
  }
  function boom() {
    const a = audio(); if (!a) return; const t = a.currentTime;
    const o = a.createOscillator(); o.type = "sine"; o.frequency.setValueAtTime(110, t); o.frequency.exponentialRampToValueAtTime(28, t + 1.6);
    const g = a.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.9, t + 0.05); g.gain.exponentialRampToValueAtTime(0.0001, t + 2);
    o.connect(g).connect(a.destination); o.start(t); o.stop(t + 2.1);
    const s = a.createBufferSource(); s.buffer = brown; const bp = a.createBiquadFilter(); bp.type = "bandpass"; bp.Q.value = 1.5;
    bp.frequency.setValueAtTime(200, t); bp.frequency.exponentialRampToValueAtTime(1800, t + 1.2);
    const g2 = a.createGain(); g2.gain.setValueAtTime(0.0001, t); g2.gain.exponentialRampToValueAtTime(0.6, t + 0.6); g2.gain.exponentialRampToValueAtTime(0.0001, t + 1.5);
    s.connect(bp).connect(g2).connect(a.destination); s.start(t); s.stop(t + 1.6);
  }

  // ---------- visuals ----------
  const NS = "http://www.w3.org/2000/svg";
  let W = innerWidth, H = innerHeight;
  function sizeLayers() {
    W = innerWidth; H = innerHeight;
    for (const svg of [trees, bolts]) { svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("preserveAspectRatio", "none"); }
    const ground = H - 8; let d = `M0,${H} L0,${ground}`, x = 0;
    while (x < W) { const w = rnd(14, 30), h = rnd(H * .06, H * .2); d += ` L${x + w * .5},${ground - h} L${x + w},${ground}`; x += w; }
    trees.firstElementChild.setAttribute("d", d + ` L${W},${H} Z`);
  }
  function boltPts(x0, y0, x1, y1, disp, depth) {
    if (!depth) return [[x0, y0], [x1, y1]];
    const mx = (x0 + x1) / 2 + rnd(-disp, disp), my = (y0 + y1) / 2 + rnd(-disp, disp) * .3;
    return boltPts(x0, y0, mx, my, disp / 2, depth - 1).concat(boltPts(mx, my, x1, y1, disp / 2, depth - 1).slice(1));
  }
  function bolt(big, color) {
    if (calm) return;
    const g = document.createElementNS(NS, "g");
    const x0 = rnd(W * .1, W * .9), pts = boltPts(x0, -5, x0 + rnd(-W * .3, W * .3), big ? rnd(H * .6, H - 20) : rnd(H * .25, H * .5), big ? W * .45 : W * .25, 7);
    const k = Math.floor(pts.length * rnd(.3, .6)), [bx, by] = pts[k];
    const branch = boltPts(bx, by, bx + rnd(-W * .25, W * .25), by + rnd(H * .1, H * .25), W * .15, 5);
    for (const line of [pts, branch]) {
      const dd = "M" + line.map((q) => q.join(",")).join(" L");
      for (const [w, c, f] of [[8, color, "blur(4px)"], [line === pts ? 2.2 : 1.2, "#fff", ""]]) {
        const p = document.createElementNS(NS, "path");
        p.setAttribute("d", dd); p.setAttribute("fill", "none"); p.setAttribute("stroke", c);
        p.setAttribute("stroke-width", w); p.setAttribute("stroke-linejoin", "round"); if (f) p.style.filter = f;
        g.appendChild(p);
      }
    }
    bolts.appendChild(g);
    g.animate([{ opacity: 1 }, { opacity: .15 }, { opacity: 1 }, { opacity: .5 }, { opacity: 0 }], { duration: big ? 650 : 420 }).onfinish = () => g.remove();
  }
  function flash(strength, color = "#fff") {
    if (calm) return;
    flashLayer.style.background = color;
    flashLayer.animate([{ opacity: 0 }, { opacity: strength }, { opacity: strength * .1 }, { opacity: strength * .75 }, { opacity: 0 }], { duration: 520, easing: "ease-out" });
  }
  function shake(amt = 6) {
    if (calm) return;
    stage.animate(Array.from({ length: 8 }, (_, i) => ({ transform: i === 7 ? "none" : `translate(${rnd(-amt, amt)}px,${rnd(-amt, amt)}px)` })), { duration: 420 });
  }
  function spores(on) {
    if (on && !sporeLayer.children.length) for (let i = 0; i < 40; i++) {
      const d = el("span", { class: "spore" }), sz = rnd(1.5, 4);
      Object.assign(d.style, { left: rnd(0, 100) + "%", top: rnd(10, 110) + "%", width: sz + "px", height: sz + "px",
        animationDuration: rnd(8, 16) + "s", animationDelay: -rnd(0, 16) + "s" });
      d.style.setProperty("--dx", rnd(-40, 40) + "px"); sporeLayer.appendChild(d);
    }
    sporeLayer.style.opacity = on ? 1 : 0;
  }

  // ---------- timing ----------
  const later = (fn, ms) => timers.push(setTimeout(fn, ms));
  function clearLater() { timers.forEach(clearTimeout); timers = []; }

  return {
    audio, thunder, buzz, boom, sizeLayers, bolt, flash, shake, spores, later, clearLater,
    setSound(on) { soundOn = on; },
    soundRunning: () => !!ac && ac.state === "running",
  };
}
