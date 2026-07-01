# ECC Catalog Explorer (PT-BR)

Catálogo navegável, em português, dos 436 skills/agents/commands do repositório [affaan-m/ECC](https://github.com/affaan-m/ECC) — "The operating system for AI agent harnesses".

Front-end estático (HTML+JS puro, sem build step, sem dependências) com:

- Busca e filtro por categoria (Skills / Agents / Commands)
- Aba **⭐ Dia a dia** com 30 itens curados pra uso recorrente
- Toggle **PT-BR / EN** — descrição curta e corpo completo traduzidos, preservando blocos de código, comandos e nomes técnicos no original
- Lightbox pra imagem de capa

## Rodar local

Não precisa de build nem servidor especial — é um único arquivo:

```bash
python3 -m http.server 8000
# abrir http://localhost:8000/catalog.html
```

Ou simplesmente abrir `catalog.html` direto no navegador (os dados já estão embutidos no arquivo).

## Regerar o catálogo (se o ECC upstream mudar)

```bash
git clone https://github.com/affaan-m/ECC.git /tmp/ecc-upstream
cd /tmp/ecc-upstream
cp /caminho/deste/repo/extract_catalog.py .
python3 extract_catalog.py        # gera catalog.json a partir dos SKILL.md/agents/commands
# tradução: ver merge_and_build.py (espera arquivos body_batches/batch_N_pt.json)
python3 build_html.py             # gera catalog.html final
```

## Créditos

Conteúdo original (skills/agents/commands) é do projeto [ECC](https://github.com/affaan-m/ECC) por [affaan-m](https://github.com/affaan-m), licenciado MIT. Este repositório é uma camada de tradução (PT-BR) e curadoria sobre esse conteúdo — instale a versão oficial sempre em `github.com/affaan-m/ECC`.

## Licença

MIT — mesma licença do projeto original.
