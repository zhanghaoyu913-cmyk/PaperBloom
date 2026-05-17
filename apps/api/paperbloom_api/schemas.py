from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


CardType = Literal[
    "one_sentence_summary",
    "background",
    "problem",
    "core_idea",
    "method",
    "architecture",
    "formula",
    "figure",
    "experiment",
    "ablation",
    "result",
    "limitation",
    "future_work",
    "personal_insight",
    "review_question",
]

RelationType = Literal[
    "motivates",
    "solved_by",
    "depends_on",
    "improves",
    "contrasts_with",
    "validated_by",
    "limited_by",
    "inspires",
]


@dataclass(slots=True)
class Evidence:
    chunk_id: str
    page_start: int
    page_end: int
    section: str
    quote: str = ""


@dataclass(slots=True)
class PaperSection:
    section_id: str
    title: str
    page_start: int
    page_end: int
    content: str


@dataclass(slots=True)
class PaperDocument:
    paper_id: str
    title: str
    authors: list[str]
    abstract: str
    sections: list[PaperSection]


@dataclass(slots=True)
class Chunk:
    chunk_id: str
    paper_id: str
    section_id: str
    section: str
    page_start: int
    page_end: int
    text: str
    token_count: int


@dataclass(slots=True)
class Card:
    card_id: str
    paper_id: str
    type: CardType
    title: str
    level: Literal["overview", "core", "detail", "review"]
    summary: str
    why_it_matters: str
    details: list[str]
    evidence: list[Evidence]
    tags: list[str]
    confidence: float
    related_cards: list[str] = field(default_factory=list)
    user_edited: bool = False


@dataclass(slots=True)
class CardEdge:
    edge_id: str
    paper_id: str
    source_card_id: str
    target_card_id: str
    relation: RelationType
    weight: float = 0.75


@dataclass(slots=True)
class ReviewItem:
    review_id: str
    card_id: str
    question_type: Literal["multiple_choice", "short_answer", "true_false", "recall"]
    question: str
    answer: str
    choices: list[str] = field(default_factory=list)
    difficulty: int = 2
    memory_score: float = 0.5


def asdict_shallow(value: object) -> dict:
    """Convert dataclass-like objects to JSON-ready dictionaries."""
    if hasattr(value, "__dataclass_fields__"):
        result = {}
        for key in value.__dataclass_fields__:  # type: ignore[attr-defined]
            item = getattr(value, key)
            if isinstance(item, list):
                result[key] = [asdict_shallow(child) if hasattr(child, "__dataclass_fields__") else child for child in item]
            elif hasattr(item, "__dataclass_fields__"):
                result[key] = asdict_shallow(item)
            else:
                result[key] = item
        return result
    raise TypeError(f"Unsupported value: {type(value)!r}")


def evidence_from_dict(value: dict) -> Evidence:
    return Evidence(
        chunk_id=value.get("chunk_id", ""),
        page_start=int(value.get("page_start", 1)),
        page_end=int(value.get("page_end", value.get("page_start", 1))),
        section=value.get("section", ""),
        quote=value.get("quote", ""),
    )


def card_from_dict(value: dict) -> Card:
    return Card(
        card_id=value["card_id"],
        paper_id=value["paper_id"],
        type=value["type"],
        title=value["title"],
        level=value.get("level", "detail"),
        summary=value.get("summary", ""),
        why_it_matters=value.get("why_it_matters", ""),
        details=list(value.get("details", [])),
        evidence=[evidence_from_dict(item) for item in value.get("evidence", [])],
        tags=list(value.get("tags", [])),
        confidence=float(value.get("confidence", 0.5)),
        related_cards=list(value.get("related_cards", [])),
        user_edited=bool(value.get("user_edited", False)),
    )
