# Project Makefile for Webull Engine

PYTHON := python
PIP := pip
UVICORN := uvicorn
PACKAGE := Stratos

.PHONY: help venv install server backtest lint clean

help:
	@echo "Available targets:"
	@echo "  make venv       - create virtual environment (.venv)"
	@echo "  make install    - install dependencies into .venv"
	@echo "  make server     - run FastAPI server (http://localhost:8000)"
	@echo "  make backtest   - run backtest on robotics industry with ORB+VWAP"
	@echo "  make lint       - run ruff/flake8 linting"
	@echo "  make clean      - remove __pycache__ and build artifacts"

venv:
	$(PYTHON) -m venv .venv

install:
	. .venv/bin/activate && $(PIP) install -r $(PACKAGE)/requirements.txt

server:
	. .venv/bin/activate && uvicorn $(PACKAGE).app.main:app --reload --port 8000

backtest:
	. .venv/bin/activate && python -m $(PACKAGE).backtest.engine --industry robotics --strategies ORB,VWAP --initial-cash 100000
lint:
	. .venv/bin/activate && $(PIP) install ruff flake8 && ruff check $(PACKAGE) && flake8 $(PACKAGE)

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache