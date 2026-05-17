from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote
from uuid import uuid4

from .sample_data import SAMPLE_CARDS, SAMPLE_PAPER
from .schemas import asdict_shallow, card_from_dict
from .services.card_engine import generate_cards
from .services.graph_engine import generate_edges
from .services.parser import chunk_sections, extract_pdf_document
from .services.review import generate_review_item
from .storage import PaperStore, now_iso

try:
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles
except ImportError:  # pragma: no cover - allows syntax checks without deps
    FastAPI = None  # type: ignore[assignment]


def create_app():
    if FastAPI is None:
        raise RuntimeError("FastAPI is not installed. Install apps/api/requirements.txt first.")

    app = FastAPI(title="PaperBloom API", version="0.1.0")
    store = PaperStore()
    api_dir = Path(__file__).resolve().parents[1]
    web_dir = next(
        (
            candidate
            for candidate in [
                api_dir.parent / "web",
                api_dir / "web",
                Path.cwd().parent / "web",
                Path.cwd() / "web",
            ]
            if candidate.exists()
        ),
        api_dir.parent / "web",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "paperbloom-api"}

    @app.get("/api/papers")
    def list_papers() -> dict:
        papers = store.list_papers()
        if papers:
            return {"papers": papers}
        return {
            "papers": [
                {
                    "paper_id": SAMPLE_PAPER.paper_id,
                    "title": SAMPLE_PAPER.title,
                    "abstract": SAMPLE_PAPER.abstract,
                    "card_count": len(SAMPLE_CARDS),
                    "card_types": {"problem": 1, "method": 1, "experiment": 1, "limitation": 1},
                    "section_count": len(SAMPLE_PAPER.sections),
                    "folder": "Demo Garden",
                    "tags": ["world model", "robot planning"],
                    "reading_status": "reviewing",
                    "mastery": 72,
                    "favorite": True,
                    "status": "demo",
                }
            ]
        }

    @app.get("/api/library")
    def get_library() -> dict:
        papers = list_papers()["papers"]
        folders: dict[str, list[dict]] = {}
        for paper in papers:
            folders.setdefault(paper.get("folder") or "Inbox", []).append(paper)
        return {
            "folders": [
                {
                    "name": folder,
                    "paper_count": len(items),
                    "card_count": sum(int(item.get("card_count", 0)) for item in items),
                    "papers": items,
                }
                for folder, items in sorted(folders.items(), key=lambda item: item[0].lower())
            ],
            "papers": papers,
        }

    @app.post("/api/papers/upload")
    async def upload_paper(request: Request) -> dict:
        filename = unquote(request.headers.get("x-filename", "uploaded.pdf"))
        research_profile = unquote(request.headers.get("x-research-profile", ""))
        folder = unquote(request.headers.get("x-folder", "Inbox")) or "Inbox"
        raw_tags = unquote(request.headers.get("x-tags", ""))
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Please upload a PDF file.")

        paper_id = f"paper_{uuid4().hex[:12]}"
        content = await request.body()
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        pdf_path = store.save_upload(paper_id, filename, content)
        try:
            document = extract_pdf_document(pdf_path, paper_id)
            chunks = chunk_sections(document)
            cards = generate_cards(document, chunks, research_profile.strip() or None)
            edges = generate_edges(cards)
        except Exception as exc:  # pragma: no cover - returned to UI
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        payload = {
            "status": "ready",
            "source_file": filename,
            "memory": {
                "folder": folder,
                "tags": [tag.strip() for tag in raw_tags.split(",") if tag.strip()],
                "reading_status": "to_review",
                "mastery": 0,
                "favorite": False,
                "last_reviewed_at": None,
                "review_log": {},
            },
            "paper": asdict_shallow(document),
            "chunks": [asdict_shallow(chunk) for chunk in chunks],
            "cards": [asdict_shallow(card) for card in cards],
            "edges": [asdict_shallow(edge) for edge in edges],
        }
        store.save_paper(payload)
        return {
            "paper_id": paper_id,
            "status": "ready",
            "title": document.title,
            "card_count": len(cards),
            "section_count": len(document.sections),
        }

    @app.patch("/api/papers/{paper_id}/memory")
    async def update_paper_memory(paper_id: str, request: Request) -> dict:
        if paper_id == SAMPLE_PAPER.paper_id:
            raise HTTPException(status_code=400, detail="Demo paper memory is read-only.")
        try:
            changes = await request.json()
            memory = store.update_memory(paper_id, changes)
            return {"paper_id": paper_id, "memory": memory}
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="Paper not found.") from exc

    @app.post("/api/papers/{paper_id}/review")
    async def update_review_state(paper_id: str, request: Request) -> dict:
        body = await request.json()
        card_id = str(body.get("card_id", "")).strip()
        review_state = str(body.get("state", "reviewed")).strip()
        if not card_id:
            raise HTTPException(status_code=400, detail="card_id is required.")
        if paper_id == SAMPLE_PAPER.paper_id:
            return {
                "paper_id": paper_id,
                "card_id": card_id,
                "state": review_state,
                "memory": {
                    "folder": "Demo Garden",
                    "reading_status": "reviewing",
                    "mastery": 72,
                    "last_reviewed_at": now_iso(),
                },
            }
        try:
            payload = store.read_paper(paper_id)
            memory = payload.get("memory", {})
            review_log = memory.get("review_log", {}) if isinstance(memory.get("review_log"), dict) else {}
            review_log[card_id] = {"state": review_state, "reviewed_at": now_iso()}
            total = max(1, len(payload.get("cards", [])))
            score_by_state = {"mastered": 1.0, "fuzzy": 0.55, "missed": 0.2, "reread": 0.1}
            score = sum(score_by_state.get(item.get("state"), 0.45) for item in review_log.values())
            mastery = round(min(100, (score / total) * 100))
            memory.update(
                {
                    "review_log": review_log,
                    "last_reviewed_at": now_iso(),
                    "reading_status": "reviewing" if mastery < 85 else "mastered",
                    "mastery": mastery,
                }
            )
            memory = store.update_memory(paper_id, memory)
            return {"paper_id": paper_id, "card_id": card_id, "state": review_state, "memory": memory}
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="Paper not found.") from exc

    @app.get("/api/papers/{paper_id}")
    def get_paper(paper_id: str) -> dict:
        try:
            payload = store.read_paper(paper_id)
            paper = payload["paper"]
            paper["memory"] = payload.get("memory", {})
            return paper
        except KeyError:
            pass
        if paper_id != SAMPLE_PAPER.paper_id:
            raise HTTPException(status_code=404, detail="Paper not found.")
        return asdict_shallow(SAMPLE_PAPER)

    @app.get("/api/papers/{paper_id}/cards")
    def get_cards(paper_id: str) -> dict:
        try:
            payload = store.read_paper(paper_id)
            return {"cards": payload["cards"]}
        except KeyError:
            pass
        cards = [card for card in SAMPLE_CARDS if card.paper_id == paper_id]
        if not cards:
            raise HTTPException(status_code=404, detail="Paper not found.")
        return {"cards": [asdict_shallow(card) for card in cards]}

    @app.get("/api/papers/{paper_id}/graph")
    def get_graph(paper_id: str) -> dict:
        try:
            payload = store.read_paper(paper_id)
            stored_cards = [card_from_dict(item) for item in payload.get("cards", [])]
            stored_edges = payload.get("edges") or [asdict_shallow(edge) for edge in generate_edges(stored_cards)]
            return {
                "nodes": payload["cards"],
                "edges": stored_edges,
            }
        except KeyError:
            pass
        cards = [card for card in SAMPLE_CARDS if card.paper_id == paper_id]
        if not cards:
            raise HTTPException(status_code=404, detail="Paper not found.")
        edges = generate_edges(cards)
        return {
            "nodes": [asdict_shallow(card) for card in cards],
            "edges": [asdict_shallow(edge) for edge in edges],
        }

    @app.post("/api/papers/{paper_id}/ask")
    async def ask_paper(paper_id: str, request: Request) -> dict:
        body = await request.json()
        question = str(body.get("question", "")).strip()
        selected_card_id = str(body.get("card_id", "")).strip()
        cards = _cards_for_paper(store, paper_id)
        if not cards:
            raise HTTPException(status_code=404, detail="Paper not found.")
        selected = next((card for card in cards if card.card_id == selected_card_id), None)
        if selected is None:
            selected = rank_card_for_question(cards, question)
        evidence = selected.evidence[0] if selected.evidence else None
        answer = (
            f"基于卡片「{selected.title}」：{selected.summary} "
            f"这条回答来自 {evidence.section} p.{evidence.page_start} 的证据。"
            if evidence
            else f"基于卡片「{selected.title}」：{selected.summary}"
        )
        return {
            "question": question,
            "answer": answer,
            "card_id": selected.card_id,
            "evidence": asdict_shallow(evidence) if evidence else None,
        }

    @app.post("/api/cards/{card_id}/quiz")
    def create_quiz(card_id: str) -> dict:
        card = _find_card(store, card_id)
        if card is None:
            raise HTTPException(status_code=404, detail="Card not found.")
        return asdict_shallow(generate_review_item(card))

    @app.post("/api/compare")
    async def compare_papers(request: Request) -> dict:
        body = await request.json()
        paper_ids = body.get("paper_ids", [])
        if len(paper_ids) < 2:
            return demo_compare()
        left_cards = _cards_for_paper(store, paper_ids[0])
        right_cards = _cards_for_paper(store, paper_ids[1])
        if not left_cards or not right_cards:
            raise HTTPException(status_code=404, detail="One or more papers were not found.")
        return {
            "dimensions": [
                compare_dimension("problem", left_cards, right_cards),
                compare_dimension("method", left_cards, right_cards),
                compare_dimension("experiment", left_cards, right_cards),
                compare_dimension("limitation", left_cards, right_cards),
            ]
        }

    if web_dir.exists():
        assets_dir = web_dir / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/")
        def index() -> FileResponse:
            return FileResponse(web_dir / "index.html")

        @app.get("/{filename:path}")
        def web_file(filename: str) -> FileResponse:
            target = web_dir / filename
            if target.exists() and target.is_file():
                return FileResponse(target)
            return FileResponse(web_dir / "index.html")

    return app


def _cards_for_paper(store: PaperStore, paper_id: str):
    try:
        payload = store.read_paper(paper_id)
        return [card_from_dict(item) for item in payload.get("cards", [])]
    except KeyError:
        if paper_id == SAMPLE_PAPER.paper_id:
            return SAMPLE_CARDS
    return []


def _find_card(store: PaperStore, card_id: str):
    for payload in store.all_payloads():
        for item in payload.get("cards", []):
            if item.get("card_id") == card_id:
                return card_from_dict(item)
    return next((item for item in SAMPLE_CARDS if item.card_id == card_id), None)


def rank_card_for_question(cards, question: str):
    terms = {term.lower() for term in question.replace("?", " ").replace("？", " ").split() if len(term) > 2}
    if not terms:
        return cards[0]
    return max(
        cards,
        key=lambda card: len(
            terms.intersection(
                " ".join([card.title, card.summary, " ".join(card.tags), card.type]).lower().split()
            )
        ),
    )


def compare_dimension(card_type: str, left_cards, right_cards) -> dict:
    left = next((card for card in left_cards if card.type == card_type), None)
    right = next((card for card in right_cards if card.type == card_type), None)
    return {
        "dimension": card_type,
        "paper_a": left.summary if left else "No strong card found.",
        "paper_b": right.summary if right else "No strong card found.",
    }


def demo_compare() -> dict:
    return {
        "dimensions": [
            {
                "dimension": "problem",
                "paper_a": "Predict future states for robot planning.",
                "paper_b": "Generate high-quality future videos.",
            },
            {
                "dimension": "method",
                "paper_a": "Action-conditioned latent dynamics.",
                "paper_b": "Diffusion prior with video rollout.",
            },
        ]
    }
