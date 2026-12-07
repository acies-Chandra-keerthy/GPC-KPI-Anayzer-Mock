bus:      ; docker compose up -d pubsub && python -m kpi_bus.setup_bus
db:       ; for f in sql/0*.sql; do python scripts/run_sql.py $$f; done
catalog:  ; python catalog/build_agent_catalog.py
fixtures: ; python evals/make_fixtures.py
up:       ; honcho start
send:     ; python scripts/send_anomaly.py evals/fixtures/S2_top_down.json
tail:     ; python scripts/tail_bus.py
console:  ; open http://localhost:8000
test:     ; pytest -q
evals:    ; python evals/runner.py
