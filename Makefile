.PHONY: setup test starter-check lint lab grade hint checkpoint links docs docchat capstone-chaos llm-up agent-ready fakes-up fakes-down generate generate-check clean help

# Default target
.DEFAULT_GOAL := help

# Variables
PYTHON := python
UV := uv
PYTEST := pytest
MODULE ?=
M ?= $(MODULE)
V ?= 1
N ?= 1
SCALE ?= small

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

#------------------------------------------------------------------------------
# Setup and Installation
#------------------------------------------------------------------------------

setup: ## Install all dependencies and set up the development environment
	@echo "$(BLUE)Setting up development environment...$(NC)"
	$(UV) sync --all-extras
	$(UV) run pre-commit install
	@echo "$(GREEN)Setup complete!$(NC)"

setup-minimal: ## Install core dependencies only (no optional extras)
	@echo "$(BLUE)Installing core dependencies...$(NC)"
	$(UV) sync
	@echo "$(GREEN)Minimal setup complete!$(NC)"

#------------------------------------------------------------------------------
# Testing
#------------------------------------------------------------------------------

test: ## Run all tests (solutions must pass)
	@echo "$(BLUE)Running all tests...$(NC)"
	$(UV) run $(PYTEST) tests/ -v

test-module: ## Run tests for a specific module (M=module_id)
ifndef M
	@echo "$(RED)Error: M=module_id is required$(NC)"
	@echo "Usage: make test-module M=1.4"
	@exit 1
endif
	@echo "$(BLUE)Running tests for module $(M)...$(NC)"
	$(UV) run $(PYTEST) modules/**/$(M)*/tests/ -v

starter-check: ## Verify that starter code fails tests (as expected)
	@echo "$(BLUE)Checking starter code fails appropriately...$(NC)"
	$(UV) run $(PYTHON) -m tools.starter_check

#------------------------------------------------------------------------------
# Code Quality
#------------------------------------------------------------------------------

lint: ## Run linting (ruff + mypy)
	@echo "$(BLUE)Running linters...$(NC)"
	$(UV) run ruff check .
	$(UV) run ruff format --check .
	$(UV) run mypy aide/ tools/ --ignore-missing-imports

lint-fix: ## Auto-fix linting issues
	@echo "$(BLUE)Fixing linting issues...$(NC)"
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

#------------------------------------------------------------------------------
# Grading and Assessment
#------------------------------------------------------------------------------

lab: ## Run lab tests for a module (M=module_id)
ifndef M
	@echo "$(RED)Error: M=module_id is required$(NC)"
	@echo "Usage: make lab M=1.4"
	@exit 1
endif
	@echo "$(BLUE)Running lab for module $(M)...$(NC)"
	$(UV) run $(PYTEST) modules/**/$(M)*/lab/tests/ -v

grade: ## Grade a module or all modules (M=module_id optional)
ifdef M
	@echo "$(BLUE)Grading module $(M)...$(NC)"
	$(UV) run aide-grade test $(M)
else
	@echo "$(BLUE)Grading all modules...$(NC)"
	$(UV) run aide-grade test
endif

hint: ## Show hint for a module (M=module_id, N=1|2|3)
ifndef M
	@echo "$(RED)Error: M=module_id is required$(NC)"
	@echo "Usage: make hint M=1.4 N=1"
	@exit 1
endif
	@echo "$(BLUE)Showing hint $(N) for module $(M)...$(NC)"
	$(UV) run aide-grade hint --module=$(M) --tier=$(N)

checkpoint: ## Install checkpoint code for a module (M=module_id)
ifndef M
	@echo "$(RED)Error: M=module_id is required$(NC)"
	@echo "Usage: make checkpoint M=1.4"
	@exit 1
endif
	@echo "$(BLUE)Installing checkpoint for module $(M)...$(NC)"
	$(UV) run aide-grade checkpoint $(M)

agent-ready: ## Score agent-readiness for a path (default: current project)
	@echo "$(BLUE)Scoring agent-readiness...$(NC)"
	$(UV) run $(PYTHON) -m aide.score.scorer $(or $(PATH),.)

progress: ## Generate progress report
	@echo "$(BLUE)Generating progress report...$(NC)"
	$(UV) run aide-grade progress

#------------------------------------------------------------------------------
# Data Generation
#------------------------------------------------------------------------------

generate: ## Generate Northpeak data (SCALE=small|medium|large)
	@echo "$(BLUE)Generating Northpeak data at scale=$(SCALE)...$(NC)"
	$(UV) run aide-generate --scale=$(SCALE)

generate-check: ## Verify generator determinism
	@echo "$(BLUE)Checking generator determinism...$(NC)"
	$(UV) run $(PYTHON) -m datasets.generators.checksum --verify

#------------------------------------------------------------------------------
# Documentation
#------------------------------------------------------------------------------

docs: ## Build documentation
	@echo "$(BLUE)Building documentation...$(NC)"
	$(UV) run mkdocs build

docs-serve: ## Serve documentation locally
	@echo "$(BLUE)Serving documentation at http://localhost:8000...$(NC)"
	$(UV) run mkdocs serve

links: ## Check all links in documentation and lessons
	@echo "$(BLUE)Checking links...$(NC)"
	$(UV) run $(PYTHON) -m tools.check_links

#------------------------------------------------------------------------------
# Projects
#------------------------------------------------------------------------------

docchat: ## Run DocChat project (V=1|2|3)
	@echo "$(BLUE)Running DocChat v$(V)...$(NC)"
	$(UV) run streamlit run projects/docchat/v$(V)/app.py

capstone-chaos: ## Run capstone chaos harness
	@echo "$(BLUE)Running capstone chaos harness...$(NC)"
	$(UV) run $(PYTHON) -m capstone.chaos.harness

#------------------------------------------------------------------------------
# Local Services
#------------------------------------------------------------------------------

llm-up: ## Start local LLM (Ollama with Llama 3.2 3B)
	@echo "$(BLUE)Starting local LLM...$(NC)"
	@which ollama > /dev/null || (echo "$(RED)Ollama not installed. See: https://ollama.ai$(NC)" && exit 1)
	ollama pull llama3.2:3b
	ollama serve &
	@echo "$(GREEN)Local LLM ready!$(NC)"

llm-down: ## Stop local LLM
	@echo "$(BLUE)Stopping local LLM...$(NC)"
	-pkill ollama

fakes-up: ## Start fake API servers
	@echo "$(BLUE)Starting fake API servers...$(NC)"
	$(UV) run $(PYTHON) -m fakes.server &
	@echo "$(GREEN)Fake APIs running on ports 9001-9005$(NC)"

fakes-down: ## Stop fake API servers
	@echo "$(BLUE)Stopping fake API servers...$(NC)"
	-pkill -f "fakes.server"

#------------------------------------------------------------------------------
# Docker Compose Profiles
#------------------------------------------------------------------------------

docker-up: ## Start Docker services (PROFILE=pgvector|observability|lineage|streaming|storage)
ifdef PROFILE
	@echo "$(BLUE)Starting Docker profile: $(PROFILE)...$(NC)"
	docker compose --profile $(PROFILE) up -d
else
	@echo "$(BLUE)Starting all Docker profiles...$(NC)"
	docker compose up -d
endif

docker-down: ## Stop Docker services
	@echo "$(BLUE)Stopping Docker services...$(NC)"
	docker compose down

#------------------------------------------------------------------------------
# Cleanup
#------------------------------------------------------------------------------

clean: ## Clean generated files and caches
	@echo "$(BLUE)Cleaning up...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ site/ .coverage htmlcov/
	@echo "$(GREEN)Clean complete!$(NC)"

#------------------------------------------------------------------------------
# Help
#------------------------------------------------------------------------------

help: ## Show this help message
	@echo "$(BLUE)AI Data Engineer: From Zero to Expert$(NC)"
	@echo ""
	@echo "Available targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "Examples:"
	@echo "  make setup                  # Set up dev environment"
	@echo "  make test                   # Run all tests"
	@echo "  make lab M=1.4              # Run lab for module 1.4"
	@echo "  make grade M=1.4            # Grade module 1.4"
	@echo "  make hint M=1.4 N=2         # Show hint tier 2 for module 1.4"
	@echo "  make checkpoint M=1.4       # Install checkpoint for module 1.4"
	@echo "  make docchat V=2            # Run DocChat version 2"
	@echo "  make generate SCALE=medium  # Generate medium-scale data"
