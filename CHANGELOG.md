# Changelog

## 1.0.0 — 2026-12-16

- Seed determinístico de tabelas relacionais fictícias a partir de schema
  JSON: ordem topológica por FK (ciclo é erro), tipos realistas
  (nome/email/cidade/produto/preço/data/status…), integridade referencial
  e unicidade de e-mails conferidas, saída em JSON e INSERTs SQL.
- Interface bandeja de mudas com etiquetas em 127.0.0.1:7780, CLI e API JSON.
