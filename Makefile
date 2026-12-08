.PHONY: setup test evals cp1 cp2 cp3 cp4 cp5 cp6 cp7 pins up down offline
PY ?= python3
setup:            ## install dependencies
	$(PY) -m pip install -r requirements.txt
test:             ## unit tests, offline
	FDE_FAKE_LLM=1 $(PY) -m pytest -q tests
evals:            ## the eval gate (real model unless FDE_FAKE_LLM=1)
	$(PY) -m pytest -q m6_quality/test_evals.py
cp1:
	$(PY) -m m1_serving.check_endpoints
cp2 cp3 cp4 cp5 cp6 cp7:
	$(PY) -m checkpoints.cp $(subst cp,,$@)
pins:             ## fail on images not pinned by digest
	$(PY) -m checkpoints.pin_check docker-compose.yml --env .env
up:
	docker compose up -d --build
down:
	docker compose down
offline:          ## run every checkpoint without a model (weak laptops, CI)
	for n in 2 3 4 5 6 7; do FDE_FAKE_LLM=1 $(PY) -m checkpoints.cp $$n || exit 1; done
