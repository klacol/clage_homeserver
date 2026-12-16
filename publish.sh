#!/usr/bin/env bash
set -euo pipefail

rm -rf build dist
python3 -m build
python3 -m twine upload dist/*
