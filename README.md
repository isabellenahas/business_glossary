# Business Glossary — Redbelt Security

MVP estático para consulta de conceitos, processos, documentos e jornadas corporativas.

## Arquitetura

```text
Excel mestre
   ↓ scripts/convert_excel.py
JSON validado
   ↓
HTML + CSS + JavaScript
   ↓
GitHub Pages
```

O site não lê o Excel diretamente. O contrato entre dados e interface está documentado em [`docs/contrato-json.md`](docs/contrato-json.md).

## Segurança de publicação

O conversor possui dois modos:

- **Produção:** exporta apenas registros com `Publicar = Sim` e `Nivel_Confidencialidade = Público`.
- **Demonstração:** `--demo` inclui registros fictícios e ativa um aviso visual no site.

O repositório vem configurado para ler `data/processed/demo`. Antes de publicar conteúdo oficial, altere `assets/js/config.js` para `data/processed/public`.

## Estrutura

```text
assets/                 interface, logos e fluxos visuais
data/source/            local esperado do Excel; não versionar
/data/processed/demo/   JSON de demonstração
/data/processed/public/ JSON filtrado para publicação
/data/schemas/          contrato JSON Schema
scripts/                conversão e validação
docs/                   arquitetura e governança
.github/workflows/       validação e GitHub Pages
tests/                   testes automatizados
```

## Executar localmente

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r scripts/requirements.txt
python scripts/convert_excel.py --input "caminho/01_BG_Cadastro_Mestre.xlsx" --output data/processed/demo --demo
python scripts/validate_json.py --data data/processed/demo --schemas data/schemas
python -m http.server 8000
```

Acesse `http://localhost:8000`.

## Gerar dados públicos

```bash
python scripts/convert_excel.py \
  --input "caminho/01_BG_Cadastro_Mestre.xlsx" \
  --output data/processed/public
```

Depois altere em `assets/js/config.js`:

```js
dataBasePath: "data/processed/public"
```

## Contribuições

Configure o endereço do Microsoft Forms em `assets/js/config.js`:

```js
contributionFormUrl: "https://forms.office.com/..."
```

## Publicação no GitHub Pages

1. Crie um repositório público no GitHub.
2. Envie esta estrutura para a branch `main`.
3. Em **Settings → Pages**, selecione **GitHub Actions**.
4. O workflow `deploy-pages.yml` publicará o site.

## Identidade visual

O MVP utiliza as cores oficiais do brandbook:

- vermelho `#9F3820`;
- preto `#222221`;
- azul escuro `#007195`;
- azul claro `#69BFDC`;
- laranja `#E55C3A`;
- amarelo `#F28E2A`.

Não altere, distorça ou separe os elementos do logotipo.
