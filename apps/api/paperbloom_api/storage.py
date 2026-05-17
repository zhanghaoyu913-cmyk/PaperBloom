from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_MEMORY = {
    "folder": "Inbox",
    "tags": [],
    "reading_status": "to_review",
    "mastery": 0,
    "favorite": False,
    "last_reviewed_at": None,
    "review_log": {},
}


class PaperStore:
    def __init__(self, root: Path | None = None) -> None:
        package_root = Path(__file__).resolve().parents[1]
        self.root = root or package_root / "data"
        self.uploads = self.root / "uploads"
        self.papers = self.root / "papers"
        self.uploads.mkdir(parents=True, exist_ok=True)
        self.papers.mkdir(parents=True, exist_ok=True)

    def save_upload(self, paper_id: str, filename: str, content: bytes) -> Path:
        suffix = Path(filename).suffix.lower() or ".pdf"
        target = self.uploads / f"{paper_id}{suffix}"
        target.write_bytes(content)
        return target

    def save_paper(self, payload: dict[str, Any]) -> None:
        payload["updated_at"] = now_iso()
        payload.setdefault("created_at", payload["updated_at"])
        payload.setdefault("memory", deepcopy(DEFAULT_MEMORY))
        payload["memory"] = normalize_memory(payload["memory"])
        target = self.papers / f"{payload['paper']['paper_id']}.json"
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def read_paper(self, paper_id: str) -> dict[str, Any]:
        target = self.papers / f"{paper_id}.json"
        if not target.exists():
            raise KeyError(paper_id)
        return json.loads(target.read_text(encoding="utf-8"))

    def list_papers(self) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for target in sorted(self.papers.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True):
            payload = json.loads(target.read_text(encoding="utf-8"))
            paper = payload.get("paper", {})
            cards = payload.get("cards", [])
            memory = normalize_memory(payload.get("memory", {}))
            results.append(
                {
                    "paper_id": paper.get("paper_id"),
                    "title": paper.get("title", "Untitled paper"),
                    "abstract": paper.get("abstract", ""),
                    "card_count": len(cards),
                    "card_types": count_card_types(cards),
                    "section_count": len(paper.get("sections", [])),
                    "folder": memory["folder"],
                    "tags": memory["tags"],
                    "reading_status": memory["reading_status"],
                    "mastery": memory["mastery"],
                    "favorite": memory["favorite"],
                    "last_reviewed_at": memory["last_reviewed_at"],
                    "updated_at": payload.get("updated_at"),
                    "status": payload.get("status", "ready"),
                }
            )
        return results

    def all_payloads(self) -> list[dict[str, Any]]:
        return [self.read_paper(item["paper_id"]) for item in self.list_papers() if item.get("paper_id")]

    def update_memory(self, paper_id: str, changes: dict[str, Any]) -> dict[str, Any]:
        payload = self.read_paper(paper_id)
        memory = normalize_memory(payload.get("memory", {}))
        allowed = {"folder", "tags", "reading_status", "mastery", "favorite", "last_reviewed_at", "review_log"}
        for key, value in changes.items():
            if key in allowed:
                memory[key] = value
        memory = normalize_memory(memory)
        payload["memory"] = memory
        self.save_paper(payload)
        return memory


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize_memory(memory: dict[str, Any]) -> dict[str, Any]:
    normalized = deepcopy(DEFAULT_MEMORY)
    normalized.update(memory or {})
    normalized["folder"] = str(normalized.get("folder") or "Inbox").strip()[:80] or "Inbox"
    tags = normalized.get("tags", [])
    if isinstance(tags, str):
        tags = [tag.strip() for tag in tags.split(",")]
    normalized["tags"] = [str(tag).strip()[:40] for tag in tags if str(tag).strip()][:12]
    normalized["reading_status"] = str(normalized.get("reading_status") or "to_review")
    try:
        normalized["mastery"] = max(0, min(100, int(float(normalized.get("mastery", 0)))))
    except (TypeError, ValueError):
        normalized["mastery"] = 0
    normalized["favorite"] = bool(normalized.get("favorite", False))
    if not isinstance(normalized.get("review_log"), dict):
        normalized["review_log"] = {}
    return normalized


def count_card_types(cards: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for card in cards:
        card_type = str(card.get("type", "unknown"))
        counts[card_type] = counts.get(card_type, 0) + 1
    return counts
