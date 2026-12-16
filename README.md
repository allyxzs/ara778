# ARA 778 — Seed de Desenvolvimento

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo ARA 778">

**Banco de dev com dados realistas — cada tabela é uma fileira da bandeja de mudas, cada linha uma mudinha com etiqueta e raiz conferida.**

O ARA 778 gera seeds determinísticos de tabelas relacionais fictícias a partir de um schema JSON (só stdlib do Python): ordena as tabelas por dependência de chave estrangeira (pais antes dos filhos, ciclo é erro claro), gera nomes/cidades/produtos/preços/datas realistas e 100% fictícios com uma seed fixa, confere a integridade referencial de cada FK e a unicidade dos e-mails, e devolve os dados em JSON e em `INSERT`s SQL na ordem de semeadura. Mesma seed + mesmo schema = mesmo canteiro, byte a byte. Local e privado: nada sai da máquina.

![print da bandeja de mudas](assets/print.png)

## Exemplo real (demo)

`./bin/ara778 demo` semeia `exemplo/schema.json` (clientes → produtos → pedidos):

```text
Seed de desenvolvimento (seed 42, referência 2026-12-15): 26 linhas fictícias
Ordem de semeadura: clientes -> produtos -> pedidos
  clientes: 8 linhas · ex.: id=1, nome=Lara Esteves, email=lara.esteves.1@exemplo.dev, cidade=Fortaleza/CE
  produtos: 6 linhas · ex.: id=1, nome=Relógio de parede, preco=631.23, estoque=46
  pedidos: 12 linhas · ex.: id=1, cliente_id=2, produto_id=4, quantidade=24
Integridade referencial: OK (32 verificações, 0 violações)
Dados 100% fictícios (@exemplo.dev) — nunca use em produção.
```

![gráfico da bandeja de mudas](assets/grafico.svg)

## O schema

```json
{"seed": 42, "tabelas": [
  {"nome": "clientes", "quantidade": 8, "colunas": [
    {"nome": "id", "tipo": "id"}, {"nome": "nome", "tipo": "nome"},
    {"nome": "email", "tipo": "email"}, {"nome": "cidade", "tipo": "cidade"},
    {"nome": "ativo", "tipo": "bool"}]},
  {"nome": "pedidos", "quantidade": 12, "colunas": [
    {"nome": "id", "tipo": "id"},
    {"nome": "cliente_id", "tipo": "fk", "ref": "clientes"},
    {"nome": "status", "tipo": "status"}, {"nome": "criado_em", "tipo": "data"}]}
]}
```

Tipos de coluna: `id`, `nome`, `email` (derivado do nome, único, `@exemplo.dev`), `cidade`, `empresa`, `produto`, `preco`, `quantidade`/`inteiro`, `data` (até 180 dias antes da referência fixa 2026-12-15), `bool`, `status`, `texto` e `fk` (com `ref` para a tabela pai). Limites: 30 tabelas, 5.000 linhas por tabela. Pai vazio com filho referenciando é erro — não nasce FK órfã.

## Como rodar (CLI)

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara778 demo                            # seed determinístico de exemplo
./bin/ara778 gerar exemplo/schema.json       # resumo do seu schema
./bin/ara778 gerar --sql exemplo/schema.json # só os INSERTs, na ordem certa
./bin/ara778 gerar --json --seed 7 schema.json  # relatório completo, outra seed
cat schema.json | ./bin/ara778 gerar --sql   # ou pelo stdin
./bin/ara778 grafico assets/grafico.svg      # regenera a bandeja SVG (determinística)
./bin/ara778 serve                           # interface web local
./bin/ara778 --version
```

## Interface web

`./bin/ara778 serve` abre a **bandeja de mudas da sementeira** em <http://127.0.0.1:7780>: cada tabela é uma fileira de células de terra com etiqueta espetada e mudinhas brotando (passe o mouse numa célula para ver a linha), placar de integridade e o pacote de sementes para semear outro schema, com o SQL colhido embaixo.

API JSON (só localhost):

- `GET /api/health` → `{"ok":true,"agente":"ara778","versao":"1.0.0","porta":7780}`
- `GET /api/demo` → seed da demo (dados, contagens, integridade, SQL)
- `POST /api/gerar` com `{"schema": {...}, "seed": 42}` → seed completo (400 se o schema for inválido)

## Testes

```bash
make test    # python3 -m unittest discover -s tests -v (14 testes)
make check   # testes + gráfico byte a byte + demo
```

## Privacidade

Tudo roda localmente: sem rede externa, sem CDN, sem telemetria e sem dependências. O servidor escuta só em `127.0.0.1:7780`. Os dados gerados são fictícios por construção (nomes combinados de listas, e-mails `@exemplo.dev`) — servem para desenvolvimento e teste, nunca como dado de produção.

## Licença

MIT © 2026 allyxzs. Família ARA 7xx — Engenharia & Qualidade.
