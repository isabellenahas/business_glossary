document.addEventListener("DOMContentLoaded", async () => {
  const journeys = await BGData.jornadas(); const id = param("id");
  if (!id) {
    document.querySelector("#journey-list").innerHTML = journeys.filter(j=>j.ativo).map(j=>`<article class="card"><span class="badge">${escapeHtml(j.id)}</span><h3>${escapeHtml(j.nome)}</h3><p>${escapeHtml(j.descricao)}</p><a href="jornada.html?id=${encodeURIComponent(j.id)}">Abrir trilha →</a></article>`).join("");
    return;
  }
  const journey = journeys.find(j=>j.id===id); if (!journey) return;
  document.querySelector("#journey-title").textContent = journey.nome;
  document.querySelector("#journey-description").textContent = journey.descricao;
  document.querySelector("#journey-items").innerHTML = journey.itens.map((x,i)=>{ const page=x.tipoConteudo==='Conceito'?'conceito.html':'processo.html'; return `<div class="timeline-item"><div class="timeline-number">${i+1}</div><div class="card"><span class="badge badge-muted">${escapeHtml(x.tipoConteudo)}</span><h3>${escapeHtml(x.tituloEtapa||x.conteudoId)}</h3><p>${escapeHtml(x.motivoLeitura||x.descricaoEtapa)}</p><a href="${page}?id=${encodeURIComponent(x.conteudoId)}">Abrir conteúdo →</a></div></div>`; }).join("") || renderEmpty("Jornada ainda sem conteúdos.");
});
