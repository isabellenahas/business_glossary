document.addEventListener("DOMContentLoaded", async () => {
  try {
    const [manifest, domains, journeys, concepts] = await Promise.all([BGData.manifest(), BGData.dominios(), BGData.jornadas(), BGData.conceitos()]);
    document.querySelector("#kpis").innerHTML = [
      [manifest.counts.conceitos, "Conceitos"], [manifest.counts.processos, "Processos"], [manifest.counts.dominios, "Domínios"], [manifest.counts.jornadas, "Jornadas"]
    ].map(([n,l]) => `<div class="kpi"><strong>${n}</strong><span>${l}</span></div>`).join("");
    document.querySelector("#domains").innerHTML = domains.filter(d => d.ativo === "Sim" || d.ativo === true).map(d => `<article class="card"><span class="badge badge-blue">${escapeHtml(d.idDominio)}</span><h3>${escapeHtml(d.nomeDominio)}</h3><p>${escapeHtml(d.descricao)}</p><a href="conceitos.html?dominio=${encodeURIComponent(d.idDominio)}">Ver conceitos →</a></article>`).join("");
    document.querySelector("#journeys").innerHTML = journeys.filter(j => j.ativo).map(j => `<article class="card"><span class="badge">${escapeHtml(j.id)}</span><h3>${escapeHtml(j.nome)}</h3><p>${escapeHtml(j.descricao)}</p><a href="jornada.html?id=${encodeURIComponent(j.id)}">Abrir jornada →</a></article>`).join("");
    document.querySelector("#featured").innerHTML = concepts.slice(0, 6).map(c => `<article class="card"><div>${domainBadge(c.dominioPrincipal)} ${statusBadge(c.status)}</div><h3>${escapeHtml(c.termoOficial)}</h3><p>${escapeHtml(c.explicacaoSimplificada || c.definicaoOficial)}</p><a href="conceito.html?id=${encodeURIComponent(c.id)}">Consultar conceito →</a></article>`).join("") || renderEmpty("Nenhum conceito disponível para publicação.");
    document.querySelector("#hero-search").addEventListener("submit", e => { e.preventDefault(); const q = e.target.q.value.trim(); location.href = `conceitos.html?q=${encodeURIComponent(q)}`; });
  } catch (error) { document.querySelector("main").innerHTML = renderEmpty(error.message); }
});
