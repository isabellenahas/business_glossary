const BGData = (() => {
  const cache = new Map();
  async function get(file) {
    if (cache.has(file)) return cache.get(file);
    const url = `${window.BG_CONFIG.dataBasePath}/${file}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Falha ao carregar ${url}: ${response.status}`);
    const data = await response.json();
    cache.set(file, data);
    return data;
  }
  return {
    manifest: () => get("manifest.json"),
    conceitos: () => get("conceitos.json"),
    processos: () => get("processos.json"),
    dominios: () => get("dominios.json"),
    jornadas: () => get("jornadas.json"),
    searchIndex: () => get("search-index.json")
  };
})();
