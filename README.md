# PaperBloom

PaperBloom is an open-source paper reading workspace that turns research PDFs into structured, evidence-grounded, reviewable knowledge cards and visual paper maps.

PaperBloom is not positioned as another paper summarizer. The product goal is to help researchers convert papers into a reusable knowledge garden: cards, evidence, relationships, review questions, notes, and comparisons.

![PaperBloom workspace](docs/assets/paperbloom-workspace.png)

## MVP Direction

The first implementation should stay narrow:

1. Upload or import one paper.
2. Parse text into section-aware chunks.
3. Generate fixed-schema knowledge cards.
4. Bind every card to evidence from the paper.
5. Show the cards in a three-column paper workspace.
6. Add a simple paper map, review mode, and comparison surface after card quality is stable.

The project optimizes for card quality before retrieval complexity. A weak card engine makes every later feature noisy.

## Product Surface

The workspace is designed as:

```text
Outline / filters  |  Card Wall / Paper Map / Review  |  Evidence / Ask / Notes
```

Core card types:

- one sentence summary
- background
- problem
- core idea
- method
- architecture
- formula
- experiment
- result
- limitation
- future work
- personal insight
- review question

## Current Repository Contents

This scaffold includes:

- `apps/web`: static interactive prototype for the PaperBloom workspace.
- `apps/api`: FastAPI-oriented backend skeleton and pure-Python service boundaries.
- `docs/architecture.md`: system architecture and module contracts.
- `docs/card_schema.md`: card, evidence, graph, and review schemas.
- `docs/implementation_plan.md`: practical milestone plan from prototype to open-source release.
- `examples/sample_outputs`: sample card output fixtures.

## Try The Prototype

Run the local product:

```text
paperbloom/Start-PaperBloom.cmd
```

Then open:

```text
http://127.0.0.1:8787/
```

The app serves the frontend and API from the same FastAPI process. If the API is not running, `apps/web/index.html` still opens as an offline demo, but real PDF upload requires the backend.

## What Works Now

- PDF upload through the web UI.
- PDF text extraction with `pypdfium2`.
- Section-aware chunking.
- Evidence-grounded card generation.
- Card wall, paper map, timeline, review, comparison, evidence, notes, and grounded ask panel.
- Memory Library with folders, tags, reading status, mastery, and review history.
- Multi-paper comparison from saved papers in the local library.
- JSON APIs for papers, cards, graph, quiz, ask, and compare.

## Local Memory

Uploaded papers are saved under:

```text
apps/api/data/
```

This folder is ignored by git because it contains personal PDFs, extracted text, generated cards, notes, folders, tags, and review state. The API exposes this local memory through:

```text
GET   /api/library
PATCH /api/papers/{paper_id}/memory
POST  /api/papers/{paper_id}/review
POST  /api/compare
```

## Backend Direction

Recommended production stack:

```text
Frontend: Next.js + React + Tailwind + shadcn/ui + React Flow
Backend: FastAPI
Queue: RQ or Celery
Database: PostgreSQL + pgvector, or Qdrant for vector search
Storage: local storage first, MinIO later
Parser: PyMuPDF4LLM for MVP, Docling as the stronger parser path
LLM: OpenAI-compatible API, Ollama, or vLLM
```

For the MVP, `apps/api/paperbloom_api/services` keeps parser, card extraction, graph generation, and review generation separate so each part can be replaced independently.

## Design Principles

- Cards are atomic knowledge units, not paragraphs of summary.
- Every AI-generated card must cite page, section, and chunk evidence.
- Low-evidence claims should be marked low confidence instead of hidden.
- The workspace should feel calm, clean, and research-focused.
- Review and comparison are first-class outputs, not export-only features.
