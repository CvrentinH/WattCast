.PHONY: help network core batch stream down main ty ruff check push db-reset

help:
	@echo "     make network : crée le reseau wattcast pour les conteneurs docker"
	@echo "     make core : lance le compose core (postgres, pgadmin, minio)"
	@echo "     make batch : lance le compose batch (airflow, spark)"
	@echo "     make stream : lance le compose stream (kafka, flink, redis)"
	@echo "     make down : ferme tous les compose"
	@echo "     make main : lance uv run sur le module main"
	@echo "     make check : lance make ty & make ruff"
	@echo "     make db-reset : supprime les schemas et alembic_version pour tester les migrations"

network:
	docker network create wattcast

core:
	docker compose -p wattcast-core --env-file .env -f infrastructure/docker-compose.core.yml up -d --remove-orphans

batch:
	docker compose -p wattcast-batch --env-file .env -f infrastructure/docker-compose.batch.yml build spark
	docker compose -p wattcast-batch --env-file .env -f infrastructure/docker-compose.batch.yml up -d --remove-orphans
	docker exec airflow-wattcast bash -c "until airflow db check 2>/dev/null; do sleep 2; done; airflow users reset-password -u admin -p admin"

stream:
	docker compose -p wattcast-stream --env-file .env -f infrastructure/docker-compose.stream.yml up -d --remove-orphans

down:
	docker compose -p wattcast-core --env-file .env -f infrastructure/docker-compose.core.yml down
	docker compose -p wattcast-batch --env-file .env -f infrastructure/docker-compose.batch.yml down
	docker compose -p wattcast-stream --env-file .env -f infrastructure/docker-compose.stream.yml down

main:
	cd src && uv run python -m main && cd ..

ty:
	uv run ty check

ruff:
	uv run ruff check .

check: ty ruff

db-reset:
	uv run alembic downgrade base

push:
	@python -c "import subprocess, sys; msg = input('Message de commit : ').strip(); sys.exit('Annulation: Message vide.') if not msg else None; subprocess.run(['git', 'add', '.']); res = subprocess.run(['git', 'commit', '-m', msg]); res.returncode == 0 and subprocess.run(['git', 'push'])"
