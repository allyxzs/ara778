.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara778 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara778 demo

grafico:
	./bin/ara778 grafico assets/grafico.svg

serve:
	./bin/ara778 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara778 grafico /tmp/ara778-grafico-check.svg
	diff assets/grafico.svg /tmp/ara778-grafico-check.svg
	./bin/ara778 demo > /dev/null
	./bin/ara778 gerar exemplo/schema.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
