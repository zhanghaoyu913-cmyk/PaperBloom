from __future__ import annotations

from uuid import uuid4

from ..schemas import Card, CardEdge


RELATION_RULES = {
    ("one_sentence_summary", "problem"): "motivates",
    ("one_sentence_summary", "core_idea"): "motivates",
    ("problem", "method"): "solved_by",
    ("problem", "core_idea"): "solved_by",
    ("background", "problem"): "motivates",
    ("method", "architecture"): "depends_on",
    ("core_idea", "method"): "depends_on",
    ("method", "experiment"): "validated_by",
    ("experiment", "result"): "validated_by",
    ("method", "limitation"): "limited_by",
    ("core_idea", "limitation"): "limited_by",
    ("limitation", "future_work"): "inspires",
    ("limitation", "personal_insight"): "inspires",
    ("core_idea", "method"): "depends_on",
}


def generate_edges(cards: list[Card]) -> list[CardEdge]:
    edges: list[CardEdge] = []
    for source in cards:
        for target in cards:
            if source.card_id == target.card_id:
                continue
            relation = RELATION_RULES.get((source.type, target.type))
            if relation:
                edges.append(
                    CardEdge(
                        edge_id=f"edge_{uuid4().hex[:12]}",
                        paper_id=source.paper_id,
                        source_card_id=source.card_id,
                        target_card_id=target.card_id,
                        relation=relation,  # type: ignore[arg-type]
                        weight=0.78,
                    )
                )
    if edges:
        return dedupe_edges(edges)

    return [
        CardEdge(
            edge_id=f"edge_{uuid4().hex[:12]}",
            paper_id=cards[index].paper_id,
            source_card_id=cards[index].card_id,
            target_card_id=cards[index + 1].card_id,
            relation="inspires",
            weight=0.52,
        )
        for index in range(max(0, len(cards) - 1))
    ]


def dedupe_edges(edges: list[CardEdge]) -> list[CardEdge]:
    seen: set[tuple[str, str, str]] = set()
    result: list[CardEdge] = []
    for edge in edges:
        key = (edge.source_card_id, edge.target_card_id, edge.relation)
        if key in seen:
            continue
        seen.add(key)
        result.append(edge)
    return result
