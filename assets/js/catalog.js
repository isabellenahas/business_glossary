document.addEventListener("DOMContentLoaded", async () => {
  const type = document.body.dataset.catalog;
  const isConcept = type === "conceitos";
  const items = isConcept ? await BGData.conceitos() : await BGData.processos();
  const domains = await BGData.dominios();
  const q0 = param("q") || ""; const d0 = param("dominio") || "";
  const q = document.querySelector("#q"); const d = document.querySelector("#domain");
  q.value = q0;
  d.innerHTML = `<option value="">Todos os domínios</option>` + domains.map(x => `<option value="${escapeHtml(x.idDominio)}">${escapeHtml(x.nomeDominio)}</option>`).join("");
  d.value = d0;
  function render() {
    const term = q.value.trim().toLocaleLowerCase("pt-BR"); const dom = d.value;
    const filtered = items.filter(item => {
      const title = isConcept ? item.termoOficial : item.nome;
      const description = isConcept ? `${item.definicaoOficial||""} ${item.explicacaoSimplificada||""} ${item.sigla||""} ${(item.tags||[]).join(" ")}` : `${item.objetivo||""} ${item.escopo||""}`;
      const matchesTerm = !term || `${title} ${description}`.toLocaleLowerCase("pt-BR").includes(term);
      const matchesDomain = !dom || item.dominioPrincipal?.id === dom;
      return matchesTerm && matchesDomain;
    });
    document.querySelector("#count").textContent = `${filtered.length} resultado(s)`;
    document.querySelector("#results").innerHTML = filtered.map(item => {
      const title = isConcept ? item.termoOficial : item.nome;
      const desc = isConcept ? item.explicacaoSimplificada || item.definicaoOficial : item.objetivo;
      const page = isConcept ? "conceito.html" : "processo.html";
      return `<article class="card"><div>${domainBadge(item.dominioPrincipal)} ${statusBadge(item.status)}</div><h3>${escapeHtml(title)}</h3><p>${escapeHtml(desc)}</p><a href="${page}?id=${encodeURIComponent(item.id)}">Abrir ficha →</a></article>`;
    }).join("") || renderEmpty("Nenhum resultado encontrado.");
  }
  q.addEventListener("input", render); d.addEventListener("change", render); render();
});
