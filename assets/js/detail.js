document.addEventListener("DOMContentLoaded", async () => {
  const type = document.body.dataset.detail; const id = param("id");
  const items = type === "conceito" ? await BGData.conceitos() : await BGData.processos();
  const item = items.find(x => x.id === id);
  if (!item) { document.querySelector("main").innerHTML = renderEmpty("Registro não encontrado."); return; }
  if (type === "conceito") renderConcept(item); else renderProcess(item);
});
function info(label, value) { return `<div class="info-row"><strong>${escapeHtml(label)}</strong><span>${escapeHtml(value ?? "Não informado")}</span></div>`; }
function renderConcept(c) {
  document.title = `${c.termoOficial} | Business Glossary`;
  document.querySelector("#detail-title").textContent = c.termoOficial;
  document.querySelector("#detail-subtitle").textContent = c.explicacaoSimplificada || "";
  document.querySelector("#detail-meta").innerHTML = `${domainBadge(c.dominioPrincipal)} ${statusBadge(c.status)} <span class="badge badge-muted">${escapeHtml(c.id)}</span>`;
  document.querySelector("#main-content").innerHTML = `
    <section class="card"><h2>Definição oficial</h2><p>${escapeHtml(c.definicaoOficial)}</p></section>
    <section class="card"><h2>Como entender</h2><p>${escapeHtml(c.explicacaoSimplificada)}</p><h3>Contexto de uso</h3><p>${escapeHtml(c.contextoUso)}</p></section>
    <section class="grid grid-2"><article class="card"><h3>Exemplo</h3><p>${escapeHtml(c.exemploConcreto)}</p></article><article class="card"><h3>O que não é</h3><p>${escapeHtml(c.contraexemplo)}</p></article></section>
    <section class="card"><h2>Processos relacionados</h2>${(c.processosRelacionados||[]).map(p=>`<p><a href="processo.html?id=${encodeURIComponent(p.id)}">${escapeHtml(p.id)}</a> — ${escapeHtml(p.tipoUso||"")}</p>`).join("") || renderEmpty("Nenhum processo relacionado.")}</section>`;
  document.querySelector("#side-content").innerHTML = `<section class="card"><h3>Governança</h3><div class="info-list">${info("Categoria",c.categoriaPrincipal?.nome)}${info("Área responsável",c.areaResponsavel?.nome)}${info("Owner",c.cargoOwner?.nome)}${info("Aprovador",c.cargoAprovador?.nome)}${info("Criticidade",c.criticidade)}${info("Versão",c.versao)}${info("Última revisão",c.dataUltimaRevisao)}</div></section><a class="button button-primary" data-contribute href="#">Sugerir correção</a>`;
  wireContributionLinks();
}
function renderProcess(p) {
  document.title = `${p.nome} | Business Glossary`;
  document.querySelector("#detail-title").textContent = p.nome;
  document.querySelector("#detail-subtitle").textContent = p.objetivo || "";
  document.querySelector("#detail-meta").innerHTML = `${domainBadge(p.dominioPrincipal)} ${statusBadge(p.status)} <span class="badge badge-muted">${escapeHtml(p.id)}</span>`;
  const artifacts = Object.entries(p.artefatos||{}).filter(([k,v])=>typeof v==='boolean').map(([k,v])=>`<span class="badge ${v?'badge-blue':'badge-muted'}">${escapeHtml(k)}: ${v?'Sim':'Não'}</span>`).join(" ");
  document.querySelector("#main-content").innerHTML = `
    <section class="card"><h2>Objetivo</h2><p>${escapeHtml(p.objetivo)}</p><h3>Escopo</h3><p>${escapeHtml(p.escopo)}</p></section>
    <section class="grid grid-2"><article class="card"><h3>Início</h3><p>${escapeHtml(p.eventoInicio)}</p></article><article class="card"><h3>Término</h3><p>${escapeHtml(p.eventoTermino)}</p></article></section>
    <section class="card"><h2>Artefatos</h2><p>${artifacts}</p></section>
    <section class="card"><h2>Conceitos utilizados</h2>${(p.conceitosRelacionados||[]).map(c=>`<p><a href="conceito.html?id=${encodeURIComponent(c.id)}">${escapeHtml(c.id)}</a> — ${escapeHtml(c.tipoUso||"")}</p>`).join("") || renderEmpty("Nenhum conceito relacionado.")}</section>`;
  document.querySelector("#side-content").innerHTML = `<section class="card"><h3>Governança</h3><div class="info-list">${info("Categoria",p.categoria?.nome)}${info("Área responsável",p.areaResponsavel?.nome)}${info("Owner",p.cargoOwner?.nome)}${info("SLA",`${p.sla?.prazo||""} ${p.sla?.unidade||""}`)}${info("Versão",p.versao)}${info("Última revisão",p.dataUltimaRevisao)}</div></section><a class="button button-primary" data-contribute href="#">Sugerir correção</a>`;
  wireContributionLinks();
}
