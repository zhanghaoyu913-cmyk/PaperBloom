# PaperBloom API Skeleton

This folder contains a FastAPI-oriented backend skeleton. It is intentionally small so the parser, card engine, graph engine, and review engine can be tested before adding queue and database infrastructure.

## Suggested Development Run

From `paperbloom/apps/api`:

```text
python -m uvicorn paperbloom_api.main:create_app --factory --host 127.0.0.1 --port 8787
```

Or from the project root on Windows:

```text
Start-PaperBloom.cmd
```

## MVP Service Boundaries

- `services/parser.py`: section-aware parsing and chunking boundary.
- `services/card_engine.py`: deterministic demo card generation and future LLM provider integration point.
- `services/graph_engine.py`: card relationship generation.
- `services/review.py`: review question generation.

The current code uses sample data for local prototyping.
