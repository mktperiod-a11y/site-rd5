// Google Analytics (gtag), loaded only when the deploy step was given a measurement ID.
// Any element with data-ga-event sends that event on click; its other data-ga-* attributes
// become the parameters in snake_case (data-ga-service -> service). Listens in the capture
// phase so the event leaves before go.js opens the new tab and moves this one.
(() => {
  const id = document.currentScript && document.currentScript.dataset.gaId;
  if (!id) return;
  window.dataLayer = window.dataLayer || [];
  function gtag() {
    window.dataLayer.push(arguments);
  }
  window.gtag = gtag;
  gtag("js", new Date());
  gtag("config", id);

  document.addEventListener(
    "click",
    (e) => {
      const el = e.target.closest("[data-ga-event]");
      if (!el) return;
      const params = { transport_type: "beacon" };
      for (const [key, value] of Object.entries(el.dataset)) {
        if (!key.startsWith("ga") || key === "gaEvent") continue;
        const name = key.slice(2).replace(/[A-Z]/g, (c) => "_" + c.toLowerCase()).replace(/^_/, "");
        params[name] = /^\d+$/.test(value) ? Number(value) : value;
      }
      gtag("event", el.dataset.gaEvent, params);
    },
    true
  );
})();
