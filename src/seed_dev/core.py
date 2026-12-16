"""Núcleo do ARA 778: seed determinístico de tabelas relacionais fictícias.

Recebe um schema JSON (tabelas, colunas tipadas, chaves estrangeiras),
ordena as tabelas por dependência (pais antes dos filhos), gera linhas
realistas e fictícias com uma seed fixa e confere a integridade
referencial de cada FK. Mesma seed + mesmo schema = mesmo seed, byte a
byte. Só biblioteca padrão, nenhum dado real, nenhuma rede.
"""
import json
import random
import re
import unicodedata
import zlib
from datetime import date, timedelta

DATA_REFERENCIA = date(2026, 12, 15)
MAX_TABELAS = 30
MAX_LINHAS_POR_TABELA = 5000

PRIMEIROS = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Felipe", "Gabi",
             "Heitor", "Iara", "João", "Lara", "Marcos", "Nina", "Otávio",
             "Paula", "Rafael", "Sofia", "Tiago", "Vera", "Yuri"]
SOBRENOMES = ["Almeida", "Barros", "Cardoso", "Duarte", "Esteves", "Farias",
              "Gomes", "Harada", "Iglesias", "Junqueira", "Klein", "Lopes",
              "Macedo", "Nogueira", "Oliveira", "Peixoto", "Queiroz",
              "Ribeiro", "Saldanha", "Teixeira"]
CIDADES = ["São Paulo/SP", "Campinas/SP", "Curitiba/PR", "Recife/PE",
           "Salvador/BA", "Belo Horizonte/MG", "Fortaleza/CE", "Manaus/AM",
           "Porto Alegre/RS", "Goiânia/GO", "Florianópolis/SC", "Vitória/ES"]
EMPRESAS = ["Padaria Trigo Real", "Oficina do Zé", "Livraria Horizonte",
            "Clínica Vitta", "Transportes Andorinha", "Floricultura Ipê",
            "Papelaria Central", "Academia Movimento", "Hotel Serra Azul",
            "Café Aroma"]
PRODUTOS = ["Caderno pautado", "Caneca de cerâmica", "Mochila urbana",
            "Teclado mecânico", "Garrafa térmica", "Cadeira ergonômica",
            "Luminária de mesa", "Fone com fio", "Relógio de parede",
            "Guarda-chuva dobrável", "Kit de ferramentas", "Vaso de barro"]
STATUS = ["novo", "pago", "enviado", "entregue", "cancelado"]
TEXTOS = ["observação fictícia de desenvolvimento", "registro gerado para teste",
          "dado de exemplo, sem valor real", "preencher na tela de dev"]

TIPOS = {"id", "nome", "email", "cidade", "empresa", "produto", "preco",
         "quantidade", "inteiro", "data", "bool", "status", "texto", "fk"}

SCHEMA_DEMO = {
    "seed": 42,
    "tabelas": [
        {"nome": "clientes", "quantidade": 8, "colunas": [
            {"nome": "id", "tipo": "id"}, {"nome": "nome", "tipo": "nome"},
            {"nome": "email", "tipo": "email"},
            {"nome": "cidade", "tipo": "cidade"},
            {"nome": "ativo", "tipo": "bool"}]},
        {"nome": "produtos", "quantidade": 6, "colunas": [
            {"nome": "id", "tipo": "id"}, {"nome": "nome", "tipo": "produto"},
            {"nome": "preco", "tipo": "preco"},
            {"nome": "estoque", "tipo": "quantidade"}]},
        {"nome": "pedidos", "quantidade": 12, "colunas": [
            {"nome": "id", "tipo": "id"},
            {"nome": "cliente_id", "tipo": "fk", "ref": "clientes"},
            {"nome": "produto_id", "tipo": "fk", "ref": "produtos"},
            {"nome": "quantidade", "tipo": "quantidade"},
            {"nome": "status", "tipo": "status"},
            {"nome": "criado_em", "tipo": "data"}]},
    ],
}

_NOME_VALIDO = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _slug(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", ".", sem_acento.lower()).strip(".")


def validar_schema(schema):
    """Valida o schema e devolve a lista de tabelas normalizada."""
    if not isinstance(schema, dict):
        raise ValueError("schema precisa ser um objeto JSON")
    tabelas = schema.get("tabelas")
    if not isinstance(tabelas, list) or not tabelas:
        raise ValueError("schema precisa de 'tabelas' (lista não vazia)")
    if len(tabelas) > MAX_TABELAS:
        raise ValueError(f"no máximo {MAX_TABELAS} tabelas por seed")
    nomes = set()
    for t in tabelas:
        if not isinstance(t, dict):
            raise ValueError("cada tabela precisa ser um objeto")
        nome = t.get("nome")
        if not isinstance(nome, str) or not _NOME_VALIDO.match(nome):
            raise ValueError(f"nome de tabela inválido: {nome!r}")
        if nome in nomes:
            raise ValueError(f"tabela duplicada: {nome}")
        nomes.add(nome)
        qtd = t.get("quantidade")
        if not isinstance(qtd, int) or isinstance(qtd, bool) or not 0 <= qtd <= MAX_LINHAS_POR_TABELA:
            raise ValueError(f"{nome}: quantidade precisa ser inteiro entre 0 e {MAX_LINHAS_POR_TABELA}")
        colunas = t.get("colunas")
        if not isinstance(colunas, list) or not colunas:
            raise ValueError(f"{nome}: precisa de 'colunas' (lista não vazia)")
        vistas = set()
        for c in colunas:
            if not isinstance(c, dict):
                raise ValueError(f"{nome}: cada coluna precisa ser um objeto")
            cnome, tipo = c.get("nome"), c.get("tipo")
            if not isinstance(cnome, str) or not _NOME_VALIDO.match(cnome):
                raise ValueError(f"{nome}: nome de coluna inválido: {cnome!r}")
            if cnome in vistas:
                raise ValueError(f"{nome}: coluna duplicada {cnome}")
            vistas.add(cnome)
            if tipo not in TIPOS:
                raise ValueError(f"{nome}.{cnome}: tipo desconhecido {tipo!r} "
                                 f"(use: {', '.join(sorted(TIPOS))})")
            if tipo == "fk" and not c.get("ref"):
                raise ValueError(f"{nome}.{cnome}: coluna fk precisa de 'ref'")
    for t in tabelas:
        for c in t["colunas"]:
            if c["tipo"] == "fk" and c["ref"] not in nomes:
                raise ValueError(f"{t['nome']}.{c['nome']}: ref para tabela "
                                 f"inexistente {c['ref']!r}")
    return tabelas


def ordem_de_semeadura(tabelas):
    """Ordena pais antes dos filhos (DFS); ciclo de FK é erro claro."""
    por_nome = {t["nome"]: t for t in tabelas}
    ordem, estado = [], {}

    def visita(nome, pilha):
        if estado.get(nome) == "pronta":
            return
        if estado.get(nome) == "visitando":
            ciclo = " -> ".join(pilha + [nome])
            raise ValueError(f"ciclo de chaves estrangeiras: {ciclo}")
        estado[nome] = "visitando"
        for c in por_nome[nome]["colunas"]:
            if c["tipo"] == "fk":
                visita(c["ref"], pilha + [nome])
        estado[nome] = "pronta"
        ordem.append(nome)

    for t in tabelas:
        visita(t["nome"], [])
    return ordem


def _valor(coluna, rng, indice, linha, ids_pais):
    tipo = coluna["tipo"]
    if tipo == "id":
        return indice + 1
    if tipo == "nome":
        return f"{rng.choice(PRIMEIROS)} {rng.choice(SOBRENOMES)}"
    if tipo == "email":
        base = linha.get("nome") or f"usuario {indice + 1}"
        return f"{_slug(str(base))}.{indice + 1}@exemplo.dev"
    if tipo == "cidade":
        return rng.choice(CIDADES)
    if tipo == "empresa":
        return rng.choice(EMPRESAS)
    if tipo == "produto":
        return rng.choice(PRODUTOS)
    if tipo == "preco":
        return round(rng.uniform(4.90, 899.90), 2)
    if tipo in ("quantidade", "inteiro"):
        return rng.randint(1, 50)
    if tipo == "data":
        return (DATA_REFERENCIA - timedelta(days=rng.randint(0, 180))).isoformat()
    if tipo == "bool":
        return rng.random() < 0.85
    if tipo == "status":
        return rng.choice(STATUS)
    if tipo == "texto":
        return rng.choice(TEXTOS)
    if tipo == "fk":
        pais = ids_pais[coluna["ref"]]
        if not pais:
            raise ValueError(f"coluna {coluna['nome']}: tabela pai "
                             f"{coluna['ref']} está vazia, sem id para referenciar")
        return rng.choice(pais)
    raise ValueError(f"tipo desconhecido: {tipo}")  # inalcançável após validar


def _sql_valor(v):
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def gerar_sql(tabelas_ordem, dados):
    linhas = ["-- seed gerado pelo ARA 778 (dados fictícios de desenvolvimento)"]
    for nome in tabelas_ordem:
        for linha in dados[nome]:
            colunas = ", ".join(linha.keys())
            valores = ", ".join(_sql_valor(v) for v in linha.values())
            linhas.append(f"INSERT INTO {nome} ({colunas}) VALUES ({valores});")
    return "\n".join(linhas) + "\n"


def conferir_integridade(tabelas, dados):
    """Confere cada FK contra os ids gerados do pai e e-mails únicos."""
    violacoes, verificacoes = [], 0
    ids = {nome: {l.get("id") for l in linhas} for nome, linhas in dados.items()}
    for t in tabelas:
        for c in t["colunas"]:
            if c["tipo"] == "fk":
                for linha in dados[t["nome"]]:
                    verificacoes += 1
                    if linha[c["nome"]] not in ids[c["ref"]]:
                        violacoes.append(f"{t['nome']}.{c['nome']}={linha[c['nome']]} "
                                         f"sem pai em {c['ref']}")
            if c["tipo"] == "email":
                emails = [l[c["nome"]] for l in dados[t["nome"]]]
                verificacoes += len(emails)
                if len(set(emails)) != len(emails):
                    violacoes.append(f"{t['nome']}.{c['nome']}: e-mails repetidos")
    return {"ok": not violacoes, "verificacoes": verificacoes,
            "violacoes": violacoes}


def gerar(schema, seed=None):
    """Gera o seed completo: dados, ordem, integridade e SQL."""
    tabelas = validar_schema(schema)
    if seed is None:
        seed = schema.get("seed", 42)
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed precisa ser um inteiro")
    ordem = ordem_de_semeadura(tabelas)
    por_nome = {t["nome"]: t for t in tabelas}
    dados, ids_pais = {}, {}
    for nome in ordem:
        t = por_nome[nome]
        rng = random.Random(seed * 1000003 ^ zlib.crc32(nome.encode()))
        linhas = []
        for i in range(t["quantidade"]):
            linha = {}
            for c in t["colunas"]:
                linha[c["nome"]] = _valor(c, rng, i, linha, ids_pais)
            linhas.append(linha)
        dados[nome] = linhas
        ids_pais[nome] = [l["id"] for l in linhas if "id" in l] or \
                         list(range(1, len(linhas) + 1))
    integridade = conferir_integridade(tabelas, dados)
    return {
        "agente": "ara778",
        "seed": seed,
        "data_referencia": DATA_REFERENCIA.isoformat(),
        "ordem": ordem,
        "contagens": {nome: len(dados[nome]) for nome in ordem},
        "total_linhas": sum(len(v) for v in dados.values()),
        "integridade": integridade,
        "tabelas": {nome: dados[nome] for nome in ordem},
        "sql": gerar_sql(ordem, dados),
    }


def relatorio_demo():
    return gerar(SCHEMA_DEMO)


def resumo_texto(rel):
    linhas = [
        f"Seed de desenvolvimento (seed {rel['seed']}, referência "
        f"{rel['data_referencia']}): {rel['total_linhas']} linhas fictícias",
        f"Ordem de semeadura: {' -> '.join(rel['ordem'])}",
    ]
    for nome in rel["ordem"]:
        primeira = rel["tabelas"][nome][0] if rel["tabelas"][nome] else {}
        amostra = ", ".join(f"{k}={v}" for k, v in list(primeira.items())[:4])
        linhas.append(f"  {nome}: {rel['contagens'][nome]} linhas · ex.: {amostra}")
    integ = rel["integridade"]
    linhas.append(f"Integridade referencial: {'OK' if integ['ok'] else 'QUEBRADA'} "
                  f"({integ['verificacoes']} verificações, "
                  f"{len(integ['violacoes'])} violações)")
    linhas.append("Dados 100% fictícios (@exemplo.dev) — nunca use em produção.")
    return "\n".join(linhas) + "\n"


def grafico_svg():
    """Bandeja de mudas em SVG: uma fileira de células por tabela da demo."""
    rel = relatorio_demo()
    cores = ["#4c956c", "#2c6e49", "#74a57f", "#95b8a2"]
    altura = 96 + len(rel["ordem"]) * 64
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{altura}" '
        f'viewBox="0 0 720 {altura}">',
        '<rect width="720" height="100%" fill="#f3ead8"/>',
        '<text x="24" y="36" font-family="Georgia,serif" font-size="21" '
        'fill="#2f3e2c">ARA 778 — bandeja de mudas do seed (demo, seed 42)</text>',
        f'<text x="24" y="58" font-family="Georgia,serif" font-size="13" '
        f'fill="#6b5b45">{rel["total_linhas"]} linhas fictícias · integridade '
        f'{"OK" if rel["integridade"]["ok"] else "QUEBRADA"} · ordem: '
        f'{" → ".join(rel["ordem"])}</text>',
    ]
    for i, nome in enumerate(rel["ordem"]):
        y = 78 + i * 64
        qtd = rel["contagens"][nome]
        partes.append(f'<text x="24" y="{y + 22}" font-family="monospace" '
                      f'font-size="14" fill="#2f3e2c">{nome} ({qtd})</text>')
        for j in range(qtd):
            x = 220 + j * 38
            partes.append(f'<rect x="{x}" y="{y}" width="32" height="32" rx="4" '
                          f'fill="#4a3728"/>')
            partes.append(f'<path d="M{x + 16} {y + 26} v-12 M{x + 16} {y + 16} '
                          f'q-9 -2 -11 -10 M{x + 16} {y + 14} q9 -2 11 -10" '
                          f'stroke="{cores[i % len(cores)]}" stroke-width="3" '
                          f'fill="none" stroke-linecap="round"/>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def schema_demo_json():
    return json.dumps(SCHEMA_DEMO, ensure_ascii=False, indent=2)
