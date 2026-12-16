import json
import sys

from .core import gerar, grafico_svg, relatorio_demo, resumo_texto
from .server import PORTA, servir

VERSAO = "1.0.0"
USO = f"""ARA 778 — Seed de Desenvolvimento (bandeja de mudas)
Banco de dev com dados realistas e fictícios, integridade conferida.
Nada sai da máquina.

Uso:
  ara778 demo                    seed determinístico de exemplo (seed 42)
  ara778 gerar [schema.json]     gera a partir do schema (sem arquivo: stdin)
  ara778 gerar --sql schema.json só os INSERTs, na ordem de semeadura
  ara778 gerar --json schema.json relatório completo em JSON
  ara778 gerar --seed 7 schema.json  outra seed, outro canteiro
  ara778 grafico [arquivo]       gera o SVG da bandeja (ou stdout)
  ara778 serve                   interface web em http://127.0.0.1:{PORTA}
  ara778 --version | --help
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    try:
        if comando in ("--version", "-v"):
            print("ara778", VERSAO)
        elif comando == "demo":
            print(resumo_texto(relatorio_demo()), end="")
        elif comando == "grafico":
            if resto:
                with open(resto[0], "w", encoding="utf-8") as f:
                    f.write(grafico_svg())
            else:
                print(grafico_svg(), end="")
        elif comando == "serve":
            servir()
        elif comando == "gerar":
            saida = "texto"
            seed = None
            arquivos = []
            i = 0
            while i < len(resto):
                a = resto[i]
                if a == "--sql":
                    saida = "sql"
                elif a == "--json":
                    saida = "json"
                elif a == "--seed" and i + 1 < len(resto):
                    i += 1
                    seed = int(resto[i])
                else:
                    arquivos.append(a)
                i += 1
            texto = (open(arquivos[0], encoding="utf-8").read()
                     if arquivos and arquivos[0] != "-" else sys.stdin.read())
            rel = gerar(json.loads(texto), seed)
            if saida == "sql":
                print(rel["sql"], end="")
            elif saida == "json":
                print(json.dumps(rel, ensure_ascii=False, indent=2))
            else:
                print(resumo_texto(rel), end="")
            if not rel["integridade"]["ok"]:
                return 2
        else:
            print("comando desconhecido:", comando, file=sys.stderr)
            print(USO)
            return 1
    except (ValueError, OSError) as e:
        print("erro:", e, file=sys.stderr)
        return 1
    return 0
