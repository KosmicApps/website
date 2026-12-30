// Runs before the page is drawn, so a saved choice doesn't flash.
(() => {
  const root = document.documentElement;
  const saved = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
  root.dataset.mode = saved("mode") || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
  root.dataset.accent = saved("accent") || "aqua";
})();
