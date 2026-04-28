.PHONY: install test lint deploy

install:
	pip install -r requirements.txt

test:
	pytest -q

lint:
	ruff check src tests notebooks

deploy:
	databricks bundle deploy --target $${TARGET:-dev}
