function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>'"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[c]));
}
function param(name) { return new URLSearchParams(location.search).get(name); }
function showDemo(manifest) {
  const banner = document.querySelector(".demo-banner");
  if (banner && manifest.demoMode) banner.style.display = "block";
}
function statusBadge(status) { return `<span class="badge badge-muted">${escapeHtml(status || "Sem status")}</span>`; }
function domainBadge(domain) { return domain ? `<span class="badge badge-blue">${escapeHtml(domain.nome || domain)}</span>` : ""; }
function renderEmpty(text) { return `<div class="empty">${escapeHtml(text)}</div>`; }
function wireContributionLinks() {
  document.querySelectorAll("[data-contribute]").forEach(a => a.href = window.BG_CONFIG.contributionFormUrl || "#");
}
document.addEventListener("DOMContentLoaded", async () => {
  wireContributionLinks();
  try { showDemo(await BGData.manifest()); } catch (_) {}
});
