.PHONY: install generate-data train-credit train-fraud train-all evaluate serve frontend dev test clean

install:
	pip install -e ".[dev]"
	cd frontend && npm install

generate-data:
	python -m backend.ml.data.synthetic_generator --output data/ --n-samples 10000

train-credit:
	python -m backend.ml.training.train_credit_risk --config backend/ml/configs/credit_risk_config.yaml

train-fraud:
	python -m backend.ml.training.train_fraud_detection --config backend/ml/configs/fraud_detection_config.yaml

train-all: train-credit train-fraud

evaluate:
	python -m backend.ml.training.evaluate --data data/test.csv

serve:
	uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

frontend:
	cd frontend && npm run dev

dev:
	@echo "Start backend and frontend in separate terminals:"
	@echo "  Terminal 1: make serve"
	@echo "  Terminal 2: make frontend"

test:
	pytest tests/ -v

clean:
	rm -rf data/*.csv backend/ml/checkpoints/*.pt backend/ml/checkpoints/*.json
	rm -f underwriting.db
