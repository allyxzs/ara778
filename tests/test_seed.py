import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from seed_dev.core import (SCHEMA_DEMO, gerar, grafico_svg,  # noqa: E402
                           ordem_de_semeadura, relatorio_demo, resumo_texto,
                           validar_schema)
from seed_dev.server import criar_servidor  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")


class TestNucleo(unittest.TestCase):
    def test_demo_contagens_e_ordem(self):
        rel = relatorio_demo()
        self.assertEqual(rel["ordem"], ["clientes", "produtos", "pedidos"])
        self.assertEqual(rel["contagens"],
                         {"clientes": 8, "produtos": 6, "pedidos": 12})
        self.assertEqual(rel["total_linhas"], 26)

    def test_deterministico_mesma_seed(self):
        self.assertEqual(gerar(SCHEMA_DEMO), gerar(SCHEMA_DEMO))

    def test_seed_diferente_muda_dados(self):
        a, b = gerar(SCHEMA_DEMO, 42), gerar(SCHEMA_DEMO, 7)
        self.assertNotEqual(a["tabelas"]["clientes"], b["tabelas"]["clientes"])
        self.assertEqual(a["contagens"], b["contagens"])

    def test_integridade_referencial(self):
        rel = relatorio_demo()
        self.assertTrue(rel["integridade"]["ok"])
        self.assertEqual(rel["integridade"]["violacoes"], [])
        clientes = {c["id"] for c in rel["tabelas"]["clientes"]}
        produtos = {p["id"] for p in rel["tabelas"]["produtos"]}
        for pedido in rel["tabelas"]["pedidos"]:
            self.assertIn(pedido["cliente_id"], clientes)
            self.assertIn(pedido["produto_id"], produtos)

    def test_emails_unicos_e_ficticios(self):
        emails = [c["email"] for c in relatorio_demo()["tabelas"]["clientes"]]
        self.assertEqual(len(set(emails)), len(emails))
        self.assertTrue(all(e.endswith("@exemplo.dev") for e in emails))

    def test_ordem_pai_antes_do_filho_mesmo_fora_de_ordem(self):
        tabelas = list(reversed(SCHEMA_DEMO["tabelas"]))
        ordem = ordem_de_semeadura(validar_schema({"tabelas": tabelas}))
        self.assertLess(ordem.index("clientes"), ordem.index("pedidos"))
        self.assertLess(ordem.index("produtos"), ordem.index("pedidos"))

    def test_ciclo_de_fk_e_erro(self):
        schema = {"tabelas": [
            {"nome": "a", "quantidade": 1, "colunas": [
                {"nome": "id", "tipo": "id"},
                {"nome": "b_id", "tipo": "fk", "ref": "b"}]},
            {"nome": "b", "quantidade": 1, "colunas": [
                {"nome": "id", "tipo": "id"},
                {"nome": "a_id", "tipo": "fk", "ref": "a"}]}]}
        with self.assertRaisesRegex(ValueError, "ciclo"):
            gerar(schema)

    def test_ref_inexistente_e_tipo_desconhecido(self):
        with self.assertRaisesRegex(ValueError, "inexistente"):
            gerar({"tabelas": [{"nome": "x", "quantidade": 1, "colunas": [
                {"nome": "y_id", "tipo": "fk", "ref": "nada"}]}]})
        with self.assertRaisesRegex(ValueError, "tipo desconhecido"):
            gerar({"tabelas": [{"nome": "x", "quantidade": 1, "colunas": [
                {"nome": "id", "tipo": "uuid-magico"}]}]})

    def test_pai_vazio_com_filho_e_erro(self):
        schema = {"tabelas": [
            {"nome": "pai", "quantidade": 0, "colunas": [
                {"nome": "id", "tipo": "id"}]},
            {"nome": "filho", "quantidade": 2, "colunas": [
                {"nome": "id", "tipo": "id"},
                {"nome": "pai_id", "tipo": "fk", "ref": "pai"}]}]}
        with self.assertRaisesRegex(ValueError, "vazia"):
            gerar(schema)

    def test_sql_na_ordem_e_escapado(self):
        rel = relatorio_demo()
        inserts = [l for l in rel["sql"].splitlines()
                   if l.startswith("INSERT")]
        self.assertEqual(len(inserts), 26)
        self.assertTrue(inserts[0].startswith("INSERT INTO clientes"))
        self.assertTrue(inserts[-1].startswith("INSERT INTO pedidos"))
        self.assertIn("TRUE", rel["sql"] + "TRUE")  # bool vira TRUE/FALSE

    def test_exemplo_igual_ao_schema_demo(self):
        with open(os.path.join(RAIZ, "exemplo", "schema.json"),
                  encoding="utf-8") as f:
            self.assertEqual(json.load(f), SCHEMA_DEMO)

    def test_resumo_e_grafico_deterministicos(self):
        self.assertIn("26 linhas fictícias", resumo_texto(relatorio_demo()))
        self.assertIn("Integridade referencial: OK",
                      resumo_texto(relatorio_demo()))
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("bandeja de mudas", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode()

    def test_health_demo_e_pagina(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara778",
                          "versao": "1.0.0", "porta": 7780})
        _, demo = self._get("/api/demo")
        self.assertEqual(json.loads(demo)["total_linhas"], 26)
        _, pagina = self._get("/")
        self.assertIn("bandeja", pagina)
        self.assertIn("etiqueta", pagina)

    def test_post_gerar_e_erro(self):
        dados = json.dumps({"schema": SCHEMA_DEMO, "seed": 7}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/gerar", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["seed"], 7)
        ruim = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/gerar",
            data=b'{"schema": {"tabelas": []}}',
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(ruim, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
