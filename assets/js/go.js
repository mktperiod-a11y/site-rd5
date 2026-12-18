// "사이트 바로가기": open the official site through go/<id>/ in a new tab. Buttons marked
// data-detail also move this tab to the service's detail page, so coming back lands there.
document.addEventListener("click", (e) => {
  const button = e.target.closest("[data-go]");
  if (!button) return;
  const root = document.body.dataset.root || "";
  window.open(`${root}go/${button.dataset.go}/`, "_blank", "noopener");
  if (!button.hasAttribute("data-detail")) return;
  // with analytics on, wait until its click event is sent (at most 0.8 s) before leaving the page
  const next = () => (location.href = `${root}webhard/${button.dataset.go}/`);
  if (!window.gtag || !button.dataset.gaEvent) return next();
  let gone = false;
  const once = () => gone || ((gone = true), next());
  document.addEventListener("ga:sent", once, { once: true });
  setTimeout(once, 800);
});
