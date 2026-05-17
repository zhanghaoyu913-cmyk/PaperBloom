from __future__ import annotations

from uuid import uuid4

from ..schemas import Card, ReviewItem


def generate_review_item(card: Card) -> ReviewItem:
    if card.type == "method":
        question = f"What mechanism does '{card.title}' use, and why does it matter?"
        answer = card.summary
        return ReviewItem(
            review_id=f"review_{uuid4().hex[:12]}",
            card_id=card.card_id,
            question_type="short_answer",
            question=question,
            answer=answer,
            difficulty=3,
            memory_score=0.5,
        )

    if card.type == "problem":
        return ReviewItem(
            review_id=f"review_{uuid4().hex[:12]}",
            card_id=card.card_id,
            question_type="multiple_choice",
            question=f"What problem does the card '{card.title}' describe?",
            choices=[
                card.summary,
                "A deployment optimization detail.",
                "A citation formatting issue.",
                "A user interface preference.",
            ],
            answer=card.summary,
            difficulty=2,
            memory_score=0.55,
        )

    return ReviewItem(
        review_id=f"review_{uuid4().hex[:12]}",
        card_id=card.card_id,
        question_type="recall",
        question=f"Recall the key idea of '{card.title}'.",
        answer=card.summary,
        difficulty=2,
        memory_score=0.5,
    )

