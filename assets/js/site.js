// KosmicApps website: the clock, the sky, the tiled desktop, the theme, and the install commands.
(() => {
  "use strict";
  const root = document.documentElement;
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const all = (selector, from = document) => [...from.querySelectorAll(selector)];
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* Private window. */ } };
  const press = (buttons, chosen) => buttons.forEach((b) => b.setAttribute("aria-pressed", b === chosen));

  const clock = document.querySelector(".clock");
  if (clock) {
    const format = new Intl.DateTimeFormat(undefined, { weekday: "short", hour: "2-digit", minute: "2-digit" });
    const tick = () => (clock.textContent = format.format(new Date()));
    tick();
    setInterval(tick, 5000);
  }

  // ---- The sky: a planet and the thousands of pieces that make up its ring.
  const canvas = document.getElementById("sky");
  let repaint = () => {};
  if (canvas) {
    const ctx = canvas.getContext("2d");
    const tilt = -0.36, flat = 0.27;
    let w, h, cx, cy, size, stars, colour, light, visible = true, last = 0, turn = 0, look = 0, aim = 0;
    let seed = 7;
    const random = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const ring = Array.from({ length: 9000 }, () => {
      // Two bands with a gap between them, denser towards the planet.
      const outer = random() < 0.36;
      const r = outer ? 2.28 + random() * 0.62 : 1.42 + Math.pow(random(), 0.8) * 0.72;
      return { r, a: random() * Math.PI * 2, v: 0.11 / Math.pow(r, 1.5), s: 0.55 + Math.pow(random(), 7) * 2.3, o: 0.2 + random() * 0.8, y: (random() - 0.5) * 0.02 };
    });
    // The accent colour with some of another one in it: `percent` of the accent.
    const mix = (percent, other) => {
      const part = (hex, i) => parseInt(hex.slice(1 + i * 2, 3 + i * 2), 16);
      return `rgb(${[0, 1, 2].map((i) => Math.round((part(colour, i) * percent + part(other, i) * (100 - percent)) / 100)).join(" ")})`;
    };
    const measure = () => {
      const ratio = Math.min(devicePixelRatio || 1, 2);
      w = canvas.clientWidth; h = canvas.clientHeight;
      canvas.width = w * ratio; canvas.height = h * ratio;
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      const narrow = w < 900;
      size = narrow ? w * 0.24 : Math.min(w * 0.135, 230);
      cx = narrow ? w * 0.82 : w * 0.785; cy = narrow ? 128 : 54 + size * 1.55;
      seed = 11;
      stars = Array.from({ length: Math.round((w * h) / 9000) }, () => [random() * w, random() * h, 0.4 + random() * 0.9, 0.15 + random() * 0.5]);
    };
    const theme = () => {
      const style = getComputedStyle(root);
      colour = style.getPropertyValue("--accent").trim();
      light = root.dataset.mode === "light";
    };
    const half = (front) => {
      for (const p of ring) {
        const a = p.a + turn * p.v;
        const depth = Math.sin(a);
        if (depth >= 0 !== front) continue;
        const x = Math.cos(a) * p.r * size, y = (depth * flat + p.y) * p.r * size;
        ctx.globalAlpha = p.o * (front ? 0.95 : 0.5) * (light ? 0.85 : 1);
        ctx.fillRect(x, y, p.s * (front ? 1.15 : 0.9), p.s * (front ? 1.15 : 0.9));
      }
    };
    const draw = () => {
      ctx.clearRect(0, 0, w, h);
      if (!light) {
        ctx.fillStyle = "#fff";
        for (const [x, y, s, o] of stars) { ctx.globalAlpha = o; ctx.fillRect(x - look * 6 * s, y, s, s); }
      }
      ctx.save();
      ctx.translate(cx - look * 16, cy);
      ctx.rotate(tilt);
      ctx.fillStyle = light ? mix(62, "#10313a") : mix(78, "#ffffff");
      half(false);
      ctx.globalAlpha = 1;
      const g = ctx.createRadialGradient(size * 0.62, -size * 0.2, size * 0.04, size * 0.24, -size * 0.06, size * 1.26);
      g.addColorStop(0, mix(70, "#ffffff"));
      g.addColorStop(0.34, colour);
      g.addColorStop(0.72, mix(light ? 62 : 34, "#0b1530"));
      g.addColorStop(1, mix(light ? 48 : 14, "#070b18"));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(0, 0, size, 0, Math.PI * 2); ctx.fill();
      // The ring's shadow across the planet.
      ctx.save();
      ctx.beginPath(); ctx.arc(0, 0, size, 0, Math.PI * 2); ctx.clip();
      ctx.globalAlpha = 0.34; ctx.strokeStyle = "#050a16"; ctx.lineWidth = size * 0.17;
      ctx.beginPath(); ctx.ellipse(0, -size * 0.1, size * 1.75, size * 1.75 * flat, 0, 0, Math.PI); ctx.stroke();
      ctx.restore();
      ctx.fillStyle = light ? mix(55, "#0d2a33") : mix(55, "#ffffff");
      half(true);
      ctx.restore();
      ctx.globalAlpha = 1;
    };
    const frame = (now) => {
      if (!visible || still.matches || document.hidden) { last = 0; return; }
      if (last) turn += Math.min(now - last, 60) / 1000;
      last = now;
      look += (aim - look) * 0.04;
      draw();
      requestAnimationFrame(frame);
    };
    const run = () => { if (!last) requestAnimationFrame(frame); };
    repaint = () => { theme(); draw(); };
    measure(); theme(); draw(); run();
    new ResizeObserver(() => { measure(); draw(); }).observe(canvas);
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) run(); }).observe(canvas);
    document.addEventListener("visibilitychange", run);
    still.addEventListener("change", run);
    addEventListener("pointermove", (e) => (aim = e.clientX / innerWidth - 0.5), { passive: true });
  }

  // ---- Accent colour and light or dark, for the whole site.
  const swatches = all("[data-set-accent]"), modes = all("[data-set-mode]");
  const showTheme = () => {
    press(swatches, swatches.find((b) => b.dataset.setAccent === root.dataset.accent));
    press(modes, modes.find((b) => b.dataset.setMode === root.dataset.mode));
    repaint();
  };
  swatches.forEach((b) => b.addEventListener("click", () => { save("accent", (root.dataset.accent = b.dataset.setAccent)); showTheme(); }));
  modes.forEach((b) => b.addEventListener("click", () => { save("mode", (root.dataset.mode = b.dataset.setMode)); showTheme(); }));
  if (swatches.length) showTheme();

  // ---- The tiled desktop: the focused window gets the room.
  const desk = document.querySelector(".desk");
  if (desk) {
    const tiles = all(".tile", desk);
    const focus = (tile, move) => {
      desk.dataset.focus = tile.dataset.tile;
      tiles.forEach((t) => t.classList.toggle("on", t === tile));
      if (move) tile.querySelector(".hit").focus({ preventScroll: true });
    };
    tiles.forEach((tile) => {
      tile.querySelector(".hit").addEventListener("click", () => focus(tile));
      tile.addEventListener("focusin", () => focus(tile));
    });
    // Like Super and the arrow keys in COSMIC: mail on the left, the other two stacked on the right.
    const next = {
      mail: { ArrowRight: "workspace" },
      workspace: { ArrowLeft: "mail", ArrowDown: "theme" },
      theme: { ArrowLeft: "mail", ArrowUp: "workspace" },
    };
    addEventListener("keydown", (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (e.target !== document.body && !desk.contains(e.target)) return;
      const to = next[desk.dataset.focus][e.key];
      // Up and down still scroll the page unless the desktop has the focus.
      if (!to || (e.target === document.body && /Up|Down/.test(e.key))) return;
      const box = desk.getBoundingClientRect();
      if (box.bottom < 0 || box.top > innerHeight) return;
      e.preventDefault();
      focus(tiles.find((t) => t.dataset.tile === to), true);
    });
  }

  // ---- Buttons that swap one picture for another.
  all("[data-swap]").forEach((group) => {
    const buttons = all("button[data-show]", group);
    const items = all(".swap > *", group.closest("[data-swap-root]") || group);
    buttons.forEach((b) => b.addEventListener("click", () => {
      press(buttons, b);
      items.forEach((item) => item.classList.toggle("on", item.dataset.item === b.dataset.show));
    }));
  });

  // ---- The mail tour.
  const steps = all(".step"), mark = document.querySelector(".mark");
  if (steps.length && mark) {
    const shots = all(".frame img");
    const show = (step) => {
      steps.forEach((s) => s.classList.toggle("on", s === step));
      shots.forEach((img, i) => img.classList.toggle("on", i === steps.indexOf(step)));
      const [left, top, width, height] = step.dataset.mark.split(",").map((n) => n + "%");
      Object.assign(mark.style, { left, top, width, height });
    };
    const watcher = new IntersectionObserver((entries) => entries.forEach((e) => e.isIntersecting && show(e.target)), { rootMargin: "-48% 0px -48% 0px" });
    steps.forEach((s) => watcher.observe(s));
    show(steps[0]);
  }

  // ---- The install commands.
  const builder = document.querySelector(".builder");
  if (builder) {
    const base = "https://packages.kosmicapps.com/kosmicapps";
    const out = builder.querySelector("pre"), note = builder.querySelector(".note"), copy = builder.querySelector(".copy");
    const picks = all("input", builder), systems = all("[data-system]", builder);
    const workspace = picks.find((p) => p.value === "kosmic-workspace");
    let system = "apt";
    const show = () => {
      workspace.disabled = system === "zypper";
      const apps = picks.filter((p) => p.checked && !p.disabled).map((p) => p.value).join(" ");
      const lines = {
        apt: [`sudo curl -fsSLo /etc/apt/sources.list.d/kosmicapps.sources ${base}.sources`, "sudo apt update", `sudo apt install ${apps}`],
        dnf: [`sudo dnf config-manager addrepo --from-repofile=${base}.repo`, `sudo dnf install ${apps}`],
        zypper: [`sudo zypper addrepo ${base}.repo`, `sudo zypper install ${apps}`],
      }[system];
      out.textContent = apps ? lines.join("\n") : "Choose an app above.";
      copy.disabled = !apps;
      note.textContent = {
        apt: "For Pop!_OS and Ubuntu 24.04 or newer, and Debian 13 or newer.",
        dnf: "For Fedora 44 and 45.",
        zypper: "For openSUSE Tumbleweed. KosmicWorkspace isn’t tested there yet, so it’s left out.",
      }[system];
    };
    picks.forEach((p) => p.addEventListener("change", show));
    systems.forEach((b) => b.addEventListener("click", () => { system = b.dataset.system; press(systems, b); show(); }));
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(out.textContent);
        copy.textContent = "Copied";
      } catch {
        getSelection().selectAllChildren(out);
        copy.textContent = "Press Ctrl+C";
      }
      setTimeout(() => (copy.textContent = "Copy"), 1800);
    });
    show();
  }
})();
