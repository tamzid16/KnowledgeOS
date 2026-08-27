.PHONY: up down logs seed api-test web-check
up:
	docker compose up --build
down:
	docker compose down
logs:
	docker compose logs -f
seed:
	docker compose exec api python scripts/seed_demo.py
api-test:
	cd apps/api && pytest
web-check:
	cd apps/web && npm run typecheck && npm run lint && npm run build
