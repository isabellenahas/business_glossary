# Arquitetura inicial

## Camadas

1. **Fonte:** `01_BG_Cadastro_Mestre.xlsx` no SharePoint.
2. **Transformação:** script Python valida e converte as abas para JSON.
3. **Contrato:** JSON Schema versionado em `data/schemas`.
4. **Apresentação:** site estático em HTML, CSS e JavaScript.
5. **Publicação:** GitHub Pages para o MVP.

## Evolução prevista

A interface não depende de funcionalidades exclusivas do GitHub. O diretório `data/processed` pode ser substituído futuramente por uma API autenticada, preservando o contrato JSON e a maior parte dos componentes de interface.
