api:
	python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
web:
	cd frontend && npm run dev
test:
	python -m pytest backend/tests
	cd frontend && npm test
benchmark:
	python scripts/run_benchmark.py
