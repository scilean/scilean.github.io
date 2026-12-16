// The theme switch and the code tabs. The code itself is rendered by Verso (scripts/examples.sh).
// The theme is applied before the page is drawn by the inline script in <head>.

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem("theme", theme); } catch (e) {}
  themeComments();
}

// The comments under a blog post (giscus) live in an iframe with a theme of their own, which starts
// with the theme of the page. The iframe loads only when it is scrolled into view, and a message sent
// before that is lost, so the theme is sent when it changes and again when the comments first speak.
let commentsReady = false;
function themeComments() {
  const frame = document.querySelector("iframe.giscus-frame");
  if (!frame || !commentsReady) return;
  const theme = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
  frame.contentWindow.postMessage({ giscus: { setConfig: { theme } } }, "https://giscus.app");
}
window.addEventListener("message", (event) => {
  if (event.origin !== "https://giscus.app" || commentsReady) return;
  commentsReady = true;
  themeComments();
});

// The theme was switched in another tab, or in the page around the navigation frame of the reference.
window.addEventListener("storage", (event) => {
  if (event.key !== "theme") return;
  document.documentElement.dataset.theme = event.newValue === "dark" ? "dark" : "light";
  themeComments();
});

document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
  button.addEventListener("click", () => {
    setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  });
});

document.querySelectorAll("[role=tablist]").forEach((list) => {
  const tabs = [...list.querySelectorAll("[role=tab]")];
  const select = (tab) => {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => select(tab));
    tab.addEventListener("keydown", (e) => {
      const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { const next = tabs[(i + d + tabs.length) % tabs.length]; select(next); next.focus(); }
    });
  });
});
