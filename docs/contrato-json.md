# Contrato JSON — Business Glossary

Versão do contrato: **1.0.0**.

## Princípios

1. O Excel é a fonte de carga do MVP; o site lê somente JSON.
2. IDs são imutáveis e usados como chaves de integração.
3. Relações muitos-para-muitos são mantidas como arrays de referências e também em `relacionamentos.json`.
4. Em produção, só são exportados registros com `Publicar = Sim` e `Nivel_Confidencialidade = Público`.
5. `--demo` é exclusivamente para prototipação e ativa um aviso visível no site.
6. Datas são serializadas em ISO 8601 (`YYYY-MM-DD` ou timestamp ISO).
7. Campos multivalorados do Excel são separados por `;` e convertidos para arrays.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `manifest.json` | Versão, data de geração, modo e contagens |
| `conceitos.json` | Conceitos enriquecidos com referências |
| `processos.json` | Processos enriquecidos com conceitos, áreas, sistemas e documentos |
| `dominios.json` | Cadastro de domínios |
| `categorias.json` | Cadastro de categorias |
| `areas.json` | Cadastro de áreas |
| `cargos.json` | Cadastro de cargos/funções |
| `sistemas.json` | Cadastro de sistemas |
| `indicadores.json` | Cadastro de indicadores |
| `jornadas.json` | Jornadas e ordem dos conteúdos |
| `documentos.json` | Metadados dos documentos de processo |
| `relacionamentos.json` | Relações normalizadas |
| `search-index.json` | Índice leve para busca client-side |

## Política de compatibilidade

- Mudança compatível: inclusão de campo opcional — incrementa versão minor.
- Mudança incompatível: remoção, renomeação ou alteração de tipo — incrementa versão major.
- Correções sem alteração de contrato — incrementa versão patch.

## Exemplo de conceito

```json
{
  "id": "BG-FIN-0001",
  "termoOficial": "Data de início do contrato",
  "definicaoOficial": "A CONFIRMAR",
  "dominioPrincipal": {"id": "DOM-FIN", "nome": "Financeiro & Contratos"},
  "status": "Publicado",
  "versao": "1.0",
  "confidencialidade": "Interno",
  "publicar": true,
  "processosRelacionados": [{"id": "PRC-FIN-0001", "tipoUso": "Regra"}]
}
```

Os esquemas formais estão em `data/schemas/`.
