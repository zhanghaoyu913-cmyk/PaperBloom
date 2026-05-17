# Architecture

## System Overview

```text
PDF / arXiv
  -> parser
  -> section detector
  -> chunker
  -> embedding index
  -> card engine
  -> evidence verifier
  -> graph engine
  -> workspace UI
  -> review / ask / compare
```

## Backend Modules

### Parser

The parser returns a structured paper document:

- title
- authors
- abstract
- sections
- figures
- tables
- raw parser metadata

For the MVP, use PyMuPDF4LLM because it is lightweight. Add Docling as the stronger production parser once the card engine is stable.

### Chunker

Chunking should be section-aware. Fixed token chunking can split a method, formula explanation, or experimental result away from its context.

Each chunk stores:

- paper id
- section id
- page range
- text
- token estimate
- parser source

### Card Engine

The card engine has three phases:

1. Section summaries: summarize each section with a task-specific lens.
2. Global synthesis: consolidate problem, contribution, method, result, limitation, and insight.
3. Card emission: output strict JSON cards with evidence.

The engine should reject malformed JSON and retry with a smaller input or a repair prompt.

### Evidence Verifier

Every card needs evidence. Evidence can be:

- page range
- section title
- chunk id
- short quote
- figure or table id

Evidence verification should not prove the claim is true in a philosophical sense; it should prove the claim is grounded in text the user can inspect.

### Graph Engine

The graph engine builds card relations. It should begin with deterministic rules:

- problem -> method: `solved_by`
- method -> experiment: `validated_by`
- method -> limitation: `limited_by`
- result -> future work: `inspires`

An LLM can later add nuanced edges, but deterministic edges make the first map reliable.

### Review Engine

The review engine turns cards into questions:

- multiple choice
- short answer
- true or false
- recall the core idea
- compare with another paper

Review state is user data, not generated paper data.

## API Shape

```text
POST /api/papers/upload
GET  /api/papers/{paper_id}
GET  /api/papers/{paper_id}/cards
GET  /api/papers/{paper_id}/graph
POST /api/papers/{paper_id}/ask
POST /api/cards/{card_id}/quiz
POST /api/compare
```

## Data Storage

Recommended production storage:

- PostgreSQL for papers, sections, cards, edges, review items, notes.
- pgvector or Qdrant for chunks and semantic search.
- local storage for MVP uploads; MinIO later.
- IndexedDB for local UI cache.

The local MVP stores personal memory in `apps/api/data/`:

- uploaded PDF files
- parsed document JSON
- generated cards and graph edges
- folder and tag metadata
- reading status and mastery
- per-card review log

This is deliberately gitignored so personal paper libraries are not committed.

## Pipeline State

Each paper should track pipeline stages:

```text
uploaded
parsed
chunked
embedded
cards_generated
verified
graph_generated
ready
failed
```

This keeps the UI transparent and makes worker retries simple.
