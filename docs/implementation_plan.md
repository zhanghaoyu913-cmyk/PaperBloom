# PaperBloom Implementation Plan

## Product Bet

PaperBloom should win by producing high-quality, reusable paper cards. The product should not compete on chat alone. Chat is useful, but the durable artifact is the card graph.

## V0.1: Card Quality MVP

Goal: upload a PDF and generate credible cards with evidence.

Deliverables:

- PDF upload endpoint. Done for local MVP.
- Local file persistence. Done for local MVP.
- Parser abstraction with pypdfium2 for MVP, PyMuPDF4LLM/Docling later.
- Section-aware chunking. Done for local MVP.
- Deterministic card schema. Done.
- LLM provider interface. Next.
- Evidence binding by `paper_id`, `section`, `page_range`, and `chunk_id`. Done.
- Card wall UI. Done.
- Evidence side panel. Done.

Acceptance criteria:

- A user can inspect why a card exists.
- A card can be exported as JSON or Markdown.
- Cards without evidence are visibly low confidence.

## V0.2: Editable Knowledge Cards

Goal: make cards useful as long-term research notes.

Deliverables:

- Card edit, favorite, merge, split.
- Tag search.
- Markdown export.
- Anki CSV export.
- Local-first browser cache.
- User notes attached to cards and papers.

Acceptance criteria:

- A user can correct AI output without leaving the workspace.
- Manual edits are tracked separately from generated text.

## V0.3: Paper Map

Goal: turn card relationships into an interactive map.

Deliverables:

- Graph generation from cards.
- React Flow map.
- Relation types: `motivates`, `solved_by`, `depends_on`, `validated_by`, `limited_by`, `inspires`.
- Click node to open card and evidence.
- Drag node position persistence.

Acceptance criteria:

- A user can explain the paper from problem to method to evidence by following the map.

## V0.4: Review System

Goal: make PaperBloom a paper memory system.

Deliverables:

- Review question generation per card.
- Difficulty states: mastered, fuzzy, missed, reread.
- Daily review queue.
- Weak-point analysis by card type and tag.
- Core idea recall mode.

Acceptance criteria:

- A user can return after reading and identify what they still do not understand.

## V1.0: Open-Source Release

Goal: ship a credible public project.

Deliverables:

- Docker Compose.
- Local model support.
- arXiv import.
- Multi-paper comparison.
- Obsidian, Anki, Markdown export.
- English and Chinese README.
- Example paper library.
- Public demo.
- Contribution guide and plugin interface.

## Implementation Order

1. Build the card schema and evidence contract.
2. Build parser and chunking as testable services.
3. Add LLM card extraction with strict JSON validation.
4. Add the workspace UI.
5. Add evidence navigation.
6. Add graph generation.
7. Add review.
8. Add comparison.
9. Add packaging and deployment.

## Engineering Constraints

- Keep the API boundary stable even while parser and LLM internals change.
- Prefer structured data over free-form strings.
- Store raw parsed document output for reprocessing.
- Store generated cards separately from user-edited cards.
- Make every expensive pipeline step resumable.
