.PHONY: test lint format demo clean docker-build docker-run help

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

test: ## Run pytest suite
	pytest tests/ -v --tb=short

test-cov: ## Run tests with coverage report
	pytest tests/ --cov=src --cov-report=html --cov-report=term-missing -v

lint: ## Run black + ruff + mypy
	black --check src/ tests/
	ruff check src/ tests/
	mypy src/

format: ## Auto-format code with black
	black src/ tests/
	ruff check --fix src/ tests/

demo: ## Generate sample dataset + diversity report
	python -m src.generate --config configs/sample_config.yaml --output output/
	python -m src.analyze --input output/ --report output/reports/diversity.json --config configs/sample_config.yaml
	@echo ""
	@echo "Demo complete! Check output/ for generated samples."

demo-audio: ## Generate audio-only demo
	python -m src.generate --config configs/sample_config.yaml --output output/ --audio-only

demo-video: ## Generate video-only demo
	python -m src.generate --config configs/sample_config.yaml --output output/ --video-only

production: ## Generate full production dataset
	python -m src.generate --config configs/production_audio.yaml --output datasets/production/
	python -m src.analyze --input datasets/production/ --report datasets/production/reports/diversity.json --config configs/production_audio.yaml

clean: ## Remove generated outputs
	rm -rf output/ datasets/ test_output/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage

docker-build: ## Build Docker image
	docker build -t ai-media-pipeline .

docker-run: ## Generate dataset in Docker container
	docker run -v $(PWD)/output:/app/output ai-media-pipeline

docker-run-prod: ## Generate production dataset in Docker
	docker run -v $(PWD)/datasets:/app/output \
		-v $(PWD)/configs:/app/configs \
		ai-media-pipeline --config configs/production_audio.yaml --output output/

install: ## Install production dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -r requirements-dev.txt
