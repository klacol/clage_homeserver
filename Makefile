
.PHONY: activate init test test-report lint

activate:
	echo "Please run: uv sync"
init:
	echo "Please run: uv sync"

test:
	uv run pytest -q
test-report:
	uv run pytest --cov=clage_homeserver --cov-report=html
	open htmlcov/index.html
lint:
	uv run flake8 clage_homeserver tests --count --select=E9,F63,F7,F82 --show-source --statistics
	uv run flake8 clage_homeserver tests --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
