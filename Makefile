.PHONY: backend-install

backend-install:
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

backend-dev:
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

backend-test-chunker:
	@if [ -z "$(file)" ]; then echo 'Usage: make backend-test-chunker file="path/to/doc"'; exit 1; fi
	cd backend && . .venv/bin/activate && python scripts/test_chunker.py "$(file)"