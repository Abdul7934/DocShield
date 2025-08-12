PY = python3
VENV = .venv
PIP = $(VENV)/bin/pip
PYTHON = $(VENV)/bin/python

.PHONY: help venv install run-web run-api models format lint test clean logs admin-user

help: ## Show this help message
	@echo "DocuShield - Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

venv: ## Create virtual environment
	$(PY) -m venv $(VENV)
	@echo "Virtual environment created. Activate with: source $(VENV)/bin/activate"

install: venv ## Install dependencies
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "Dependencies installed successfully"

run-web: ## Run Flask web application
	$(PYTHON) -m app.main

run-api: ## Run FastAPI server
	$(PYTHON) -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

models: ## Download spaCy models
	$(PYTHON) scripts/download_models.py

format: ## Format code with black
	$(PYTHON) -m black app/ api/ scripts/ tests/

lint: ## Lint code with flake8
	$(PYTHON) -m flake8 app/ api/ scripts/ tests/

test: ## Run tests
	$(PYTHON) -m pytest tests/ -v

clean: ## Clean up generated files
	rm -rf __pycache__/
	rm -rf app/__pycache__/
	rm -rf api/__pycache__/
	rm -rf tests/__pycache__/
	rm -rf .pytest_cache/
	rm -rf uploads/*
	rm -rf reports/*
	rm -rf logs/*.log

logs: ## View application logs
	@if [ -f logs/docushield.log ]; then \
		tail -f logs/docushield.log; \
	else \
		echo "No log file found. Run the application first."; \
	fi

admin-user: ## Create admin user interactively
	$(PYTHON) scripts/create_admin.py

setup: install models ## Complete setup (install + models)
	@echo "Setup complete! Create an admin user with: make admin-user"

dev: ## Run both web and API servers (development)
	@echo "Starting development servers..."
	@echo "Web: http://localhost:5000"
	@echo "API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@make -j2 run-web run-api

check-setup: ## Check system setup and dependencies
	$(PYTHON) scripts/check_setup.py 