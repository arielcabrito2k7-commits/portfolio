/*
 * Projector Drift — seeded generative beam of light (p5.js instance mode).
 * Shared by index.html (fixed seed/settings) and art-lab.html (sliders).
 *
 * ProjectorDrift.mount(el, params)   -> live, interactive canvas filling `el`
 * ProjectorDrift.still(params, w, h) -> Promise<dataURL> of one rendered frame
 */
(function () {
  const DEFAULTS = {
    seed: 2408,
    lines: 170,          // streamline count (scaled down on small screens)
    segments: 150,       // vertices per streamline
    spread: 0.9,         // how much of the frame height the beam covers
    focus: 1.7,          // >1 packs lines toward the beam core
    amplitude: 0.16,     // field displacement, fraction of height
    noiseScale: 0.0017,  // spatial frequency of the field
    speed: 0.11,         // time advance per second
    cursorRadius: 170,   // px
    cursorForce: 0.85,
    flicker: 0.06,       // projector-shutter brightness modulation
    weight: 1,
    bg: '#0b0907',
    core: '#ff6a2b',     // tungsten
    warm: '#ffc28a',     // amber highlight
    spill: '#6fb8e6',    // cool edge spill
    interactive: true,
    animate: true,
  };

  function smallScreen() {
    return Math.min(window.innerWidth, window.innerHeight) < 768 || window.innerWidth < 768;
  }

  function makeSketch(el, params, onReady) {
    return function (p) {
      let P = Object.assign({}, DEFAULTS, params);
      let t0 = 0;
      let mx = -9999, my = -9999, tx = -9999, ty = -9999;
      let cBg, cCore, cWarm, cSpill;
      let w, h;

      function colors() {
        cBg = p.color(P.bg); cCore = p.color(P.core); cWarm = p.color(P.warm); cSpill = p.color(P.spill);
      }

      function size() {
        w = Math.max(2, el.clientWidth || P.width || 800);
        h = Math.max(2, el.clientHeight || P.height || 450);
      }

      function reseed() {
        p.randomSeed(P.seed);
        p.noiseSeed(P.seed);
        p.noiseDetail(3, 0.5);
        t0 = p.random(1000);
      }

      p.setup = function () {
        size();
        const c = p.createCanvas(w, h);
        c.elt.setAttribute('aria-hidden', 'true');
        const small = smallScreen();
        p.pixelDensity(P.fixedSize ? 1 : Math.min(window.devicePixelRatio || 1, small ? 1.5 : 2));
        colors();
        reseed();
        if (!P.animate) p.noLoop();
      };

      p.windowResized = function () {
        if (P.fixedSize) return;
        size();
        p.resizeCanvas(w, h);
        if (!P.animate) p.redraw();
      };

      p.setParams = function (next) {
        const reseedNeeded = next.seed !== undefined && next.seed !== P.seed;
        P = Object.assign(P, next);
        colors();
        if (reseedNeeded) reseed();
        if (!P.animate || !p.isLooping()) p.redraw();
      };

      p.getParams = function () { return Object.assign({}, P); };

      p.mouseMoved = p.touchMoved = function () {
        if (!P.interactive) return;
        tx = p.mouseX; ty = p.mouseY;
        return true; // keep native touch scrolling
      };

      p.draw = function () {
        const small = smallScreen() && !P.fixedSize;
        const n = Math.round(P.lines * (small ? 0.42 : 1));
        const seg = Math.round(P.segments * (small ? 0.6 : 1));
        const time = t0 + (P.animate ? p.millis() / 1000 : 0) * P.speed;

        // pointer easing (a hand moving through the beam)
        if (tx > -9000 && P.interactive) {
          mx = mx < -9000 ? tx : p.lerp(mx, tx, 0.12);
          my = my < -9000 ? ty : p.lerp(my, ty, 0.12);
        }

        p.blendMode(p.BLEND);
        p.background(cBg);
        p.blendMode(p.ADD);
        p.noFill();

        const flick = 1 - P.flicker + P.flicker * p.noise(time * 30, 7.7);
        const amp = P.amplitude * h;
        const R = P.cursorRadius * (small ? 0.7 : 1);
        const R2 = R * R;
        const step = (w + 80) / seg;
        const sw = P.weight * (small ? 0.9 : 1);
        p.strokeWeight(sw);

        for (let i = 0; i < n; i++) {
          const u = n === 1 ? 0 : (i / (n - 1)) * 2 - 1;           // -1..1 across the beam
          const k = Math.sign(u) * Math.pow(Math.abs(u), P.focus);   // packed toward the core
          const y0 = h * (0.5 + 0.5 * k * P.spread);
          const edge = Math.abs(k);                                  // 0 core -> 1 edge
          const env = 0.35 + 0.65 * (1 - edge * edge);               // calmer at the edges

          // temperature: core tungsten -> amber -> cool spill
          let col;
          if (edge < 0.35) col = p.lerpColor(cWarm, cCore, edge / 0.35);
          else col = p.lerpColor(cCore, cSpill, Math.min(1, (edge - 0.35) / 0.65));
          const energy = p.noise(i * 0.09, time * 0.6);
          const alpha = (28 + 120 * Math.pow(1 - edge, 2.2) * (0.5 + energy)) * flick;
          col.setAlpha(Math.min(255, alpha));
          p.stroke(col);

          p.beginShape();
          for (let s = 0; s <= seg; s++) {
            const x = -40 + s * step;
            const nx = x * P.noiseScale;
            let y = y0 + amp * env * (p.noise(nx, i * 0.022 + y0 * 0.0008, time) - 0.5) * 2
                       + amp * 0.25 * (p.noise(nx * 3.1, i * 0.05, time * 1.7) - 0.5);
            if (mx > -9000) {
              const dx = x - mx, dy = y - my;
              const d2 = dx * dx + dy * dy;
              if (d2 < R2 * 4) {
                const f = Math.exp(-d2 / R2) * P.cursorForce * R;
                y += (dy >= 0 ? 1 : -1) * f;
              }
            }
            p.vertex(x, y);
          }
          p.endShape();
        }
        p.blendMode(p.BLEND);
        if (onReady) { const cb = onReady; onReady = null; cb(p); }
      };
    };
  }

  function mount(el, params = {}) {
    const P = Object.assign({}, DEFAULTS, params);
    const inst = new p5(makeSketch(el, P), el);
    let visible = true, hidden = document.hidden;
    const sync = () => {
      if (!P.animate) return;
      if (visible && !hidden) { if (!inst.isLooping()) inst.loop(); }
      else if (inst.isLooping()) inst.noLoop();
    };
    const io = new IntersectionObserver((es) => { visible = es[0].isIntersecting; sync(); }, { rootMargin: '100px' });
    io.observe(el);
    const onVis = () => { hidden = document.hidden; sync(); };
    document.addEventListener('visibilitychange', onVis);
    return {
      p5: inst,
      setParams: (x) => inst.setParams && inst.setParams(x),
      getParams: () => inst.getParams && inst.getParams(),
      destroy() { io.disconnect(); document.removeEventListener('visibilitychange', onVis); inst.remove(); },
    };
  }

  function still(params, width, height) {
    return new Promise((resolve) => {
      const host = document.createElement('div');
      host.style.cssText = `position:fixed;left:-99999px;top:0;width:${width}px;height:${height}px;`;
      document.body.appendChild(host);
      const P = Object.assign({}, DEFAULTS, params, { animate: false, interactive: false, fixedSize: true, width, height });
      new p5(makeSketch(host, P, (p) => {
        const url = p.canvas.toDataURL('image/jpeg', 0.86);
        setTimeout(() => { p.remove(); host.remove(); }, 0);
        resolve(url);
      }), host);
    });
  }

  window.ProjectorDrift = { DEFAULTS, mount, still };
})();
