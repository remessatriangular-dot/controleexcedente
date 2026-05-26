# Excedentes Web

Aplicação web corporativa para análise de excedentes em pedidos de compras.

## Visão geral
- Importação de arquivos CSV com suporte a formatos brasileiros (vírgula decimal, dd/mm/yyyy).
- Armazenamento histórico em PostgreSQL.
- Dashboard com KPIs, rankings, gráficos modernos.
- Controle de acesso por perfis (administrador, auditor, visualizador).
- Pronta para deploy na Cloudflare (Workers/D1 ou Pages).

## Estrutura do projeto
```
excedentes-web/
├─ backend/          # API FastAPI ou Express
├─ frontend/         # Vite + React
├─ db/               # Scripts SQL e migrações
├─ docker/           # Dockerfile e compose
└─ docs/             # Documentação
```
