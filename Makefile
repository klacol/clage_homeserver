
.PHONY: activate init test test-report lint

activate:
	echo "Please run: source .env/bin/activate"
init:
	echo "Please run: python -m venv .env"

test:
	python -m pytest -q
test-report:
	python -m pytest --cov=clage_homeserver --cov-report=html
	open htmlcov/index.html
lint:
	flake8 clage_homeserver tests --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 clage_homeserver tests --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
