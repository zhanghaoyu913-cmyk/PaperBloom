from __future__ import annotations

import re
from uuid import uuid4

from ..schemas import Card, Chunk, Evidence, PaperDocument


SECTION_TYPE_HINTS = {
    "abstract": "one_sentence_summary",
    "introduction": "problem",
    "related": "background",
    "method": "method",
    "experiment": "experiment",
    "result": "result",
    "discussion": "limitation",
    "conclusion": "future_work",
}


def infer_card_type(section: str) -> str:
    lowered = section.lower()
    for key, card_type in SECTION_TYPE_HINTS.items():
        if key in lowered:
            return card_type
    return "core_idea"


def generate_cards(document: PaperDocument, chunks: list[Chunk], research_profile: str | None = None) -> list[Card]:
    cards: list[Card] = []
    keywords = extract_keywords(" ".join([document.title, document.abstract]))

    def add_card(
        card_type: str,
        title: str,
        summary: str,
        why: str,
        chunk: Chunk | None,
        details: list[str] | None = None,
        confidence: float = 0.72,
        tags: list[str] | None = None,
        level: str = "core",
    ) -> None:
        if not summary.strip():
            return
        evidence = []
        if chunk:
            evidence.append(
                Evidence(
                    chunk_id=chunk.chunk_id,
                    page_start=chunk.page_start,
                    page_end=chunk.page_end,
                    section=chunk.section,
                    quote=best_quote(chunk.text, summary),
                )
            )
        cards.append(
            Card(
                card_id=f"card_{uuid4().hex[:12]}",
                paper_id=document.paper_id,
                type=card_type,  # type: ignore[arg-type]
                title=title[:120],
                level=level,  # type: ignore[arg-type]
                summary=summary[:680],
                why_it_matters=why[:560],
                details=(details or [])[:5],
                evidence=evidence,
                tags=(tags or keywords[:4] or ["paper"])[:7],
                confidence=confidence if evidence else min(confidence, 0.48),
            )
        )

    abstract_chunk = find_chunk(chunks, ["abstract"]) or (chunks[0] if chunks else None)
    intro_chunk = find_chunk(chunks, ["introduction", "background", "paper text"]) or abstract_chunk
    method_chunk = find_chunk(chunks, ["method", "approach", "model", "architecture"])
    experiment_chunk = find_chunk(chunks, ["experiment", "evaluation"])
    result_chunk = find_chunk(chunks, ["result", "experiment", "evaluation"])
    discussion_chunk = find_chunk(chunks, ["discussion", "limitation", "conclusion"])
    formula_chunk = find_formula_chunk(chunks)

    abstract_text = document.abstract or (abstract_chunk.text if abstract_chunk else "")
    one_sentence = first_meaningful_sentence(abstract_text or document.title)
    add_card(
        "one_sentence_summary",
        f"One sentence: {document.title[:74]}",
        one_sentence,
        "This card gives the fastest possible understanding of what the paper is trying to do.",
        abstract_chunk,
        details=sentences(abstract_text, limit=3),
        confidence=0.78,
        tags=keywords[:4] + ["one sentence"],
        level="overview",
    )

    if intro_chunk:
        problem_summary = problem_sentence(intro_chunk.text)
        add_card(
            "problem",
            infer_specific_title(problem_summary, "Research problem"),
            problem_summary,
            "This defines the gap or pain point the method is meant to address.",
            intro_chunk,
            details=sentences(intro_chunk.text, limit=4),
            confidence=0.76,
            tags=keywords[:3] + ["problem"],
        )

    if method_chunk:
        method_summary = first_meaningful_sentence(method_chunk.text)
        add_card(
            "method",
            infer_specific_title(method_summary, "Core method"),
            method_summary,
            "This is the main reusable mechanism a researcher may want to compare, reproduce, or adapt.",
            method_chunk,
            details=sentences(method_chunk.text, limit=5),
            confidence=0.8,
            tags=keywords[:3] + ["method"],
        )

        architecture_summary = architecture_sentence(method_chunk.text)
        if architecture_summary:
            add_card(
                "architecture",
                infer_specific_title(architecture_summary, "Method architecture"),
                architecture_summary,
                "Architecture cards make the method easier to reconstruct as modules instead of prose.",
                method_chunk,
                details=sentences(method_chunk.text, limit=4),
                confidence=0.7,
                tags=keywords[:3] + ["architecture"],
                level="detail",
            )

    if formula_chunk:
        add_card(
            "formula",
            "Key formula or objective",
            formula_sentence(formula_chunk.text),
            "Formula cards translate symbolic or objective-heavy text into a concrete learning constraint.",
            formula_chunk,
            details=sentences(formula_chunk.text, limit=4),
            confidence=0.66,
            tags=keywords[:3] + ["formula"],
            level="detail",
        )

    if experiment_chunk:
        exp_summary = first_meaningful_sentence(experiment_chunk.text)
        add_card(
            "experiment",
            infer_specific_title(exp_summary, "Experimental setup"),
            exp_summary,
            "This card records what was actually tested, including benchmarks, baselines, or metrics when available.",
            experiment_chunk,
            details=sentences(experiment_chunk.text, limit=5),
            confidence=0.75,
            tags=keywords[:3] + ["experiment"],
            level="detail",
        )

    if result_chunk and result_chunk is not experiment_chunk:
        result_summary = result_sentence(result_chunk.text)
        add_card(
            "result",
            infer_specific_title(result_summary, "Main result"),
            result_summary,
            "Result cards connect the paper's claim to its evidence rather than treating performance as a vague win.",
            result_chunk,
            details=sentences(result_chunk.text, limit=4),
            confidence=0.72,
            tags=keywords[:3] + ["result"],
            level="detail",
        )
    elif experiment_chunk:
        result_summary = result_sentence(experiment_chunk.text)
        if result_summary and result_summary != exp_summary:
            add_card(
                "result",
                infer_specific_title(result_summary, "Main result"),
                result_summary,
                "Result cards connect the paper's claim to its evidence rather than treating performance as a vague win.",
                experiment_chunk,
                details=sentences(experiment_chunk.text, limit=4),
                confidence=0.68,
                tags=keywords[:3] + ["result"],
                level="detail",
            )

    if discussion_chunk:
        limitation_summary = limitation_sentence(discussion_chunk.text)
        add_card(
            "limitation",
            infer_specific_title(limitation_summary, "Limitation or open question"),
            limitation_summary,
            "Limitation cards are starting points for critical reading, replication risk, and future work.",
            discussion_chunk,
            details=sentences(discussion_chunk.text, limit=4),
            confidence=0.67,
            tags=keywords[:3] + ["limitation"],
            level="detail",
        )

    if research_profile:
        insight_source = method_chunk or intro_chunk or abstract_chunk
        add_card(
            "personal_insight",
            "My research lens",
            f"Viewed from the profile '{research_profile}', this paper is most useful as a source of reusable mechanisms, evaluation dimensions, or limitations to test in your own pipeline.",
            "This converts a paper from reading material into possible experiments and research decisions.",
            insight_source,
            details=[
                "Map the paper's main method to your own representation, data, or robot setting.",
                "Reuse the evaluation dimensions as a checklist for your project.",
                "Turn the limitation card into a concrete ablation or extension.",
            ],
            confidence=0.58,
            tags=["my research", *keywords[:3]],
            level="detail",
        )

    return ensure_minimum_cards(document, chunks, cards, research_profile)


def make_stub_cards(chunks: list[Chunk], research_profile: str | None = None) -> list[Card]:
    """Generate deterministic placeholder cards before LLM integration.

    The production engine should replace this with strict JSON LLM extraction and
    validation. This function preserves the target contract for UI and API work.
    """
    cards: list[Card] = []
    for chunk in chunks:
        card_type = infer_card_type(chunk.section)
        first_sentence = chunk.text.split(".")[0].strip() or chunk.text[:160]
        title = first_sentence[:72].rstrip()
        if len(first_sentence) > 72:
            title += "..."
        card_id = f"card_{uuid4().hex[:12]}"
        evidence = Evidence(
            chunk_id=chunk.chunk_id,
            page_start=chunk.page_start,
            page_end=chunk.page_end,
            section=chunk.section,
            quote=chunk.text[:260],
        )
        cards.append(
            Card(
                card_id=card_id,
                paper_id=chunk.paper_id,
                type=card_type,  # type: ignore[arg-type]
                title=title or f"{chunk.section} card",
                level="core" if card_type in {"problem", "method", "core_idea"} else "detail",
                summary=first_sentence,
                why_it_matters=_why_it_matters(card_type, research_profile),
                details=_details_from_chunk(chunk.text),
                evidence=[evidence],
                tags=_tags_for_type(card_type),
                confidence=0.62,
            )
        )
    return cards


def ensure_minimum_cards(
    document: PaperDocument,
    chunks: list[Chunk],
    cards: list[Card],
    research_profile: str | None,
) -> list[Card]:
    if len(cards) >= 5:
        return cards
    existing_types = {card.type for card in cards}
    for chunk in chunks[:8]:
        if len(cards) >= 6:
            break
        card_type = infer_card_type(chunk.section)
        if card_type in existing_types and len(cards) >= 4:
            card_type = "core_idea"
        first_sentence = first_meaningful_sentence(chunk.text)
        cards.append(
            Card(
                card_id=f"card_{uuid4().hex[:12]}",
                paper_id=document.paper_id,
                type=card_type,  # type: ignore[arg-type]
                title=infer_specific_title(first_sentence, f"{chunk.section} card"),
                level="core" if card_type in {"problem", "method", "core_idea"} else "detail",
                summary=first_sentence,
                why_it_matters=_why_it_matters(card_type, research_profile),
                details=sentences(chunk.text, limit=4),
                evidence=[
                    Evidence(
                        chunk_id=chunk.chunk_id,
                        page_start=chunk.page_start,
                        page_end=chunk.page_end,
                        section=chunk.section,
                        quote=best_quote(chunk.text, first_sentence),
                    )
                ],
                tags=_tags_for_type(card_type),
                confidence=0.6,
            )
        )
    return cards


def find_chunk(chunks: list[Chunk], names: list[str]) -> Chunk | None:
    lowered_names = [name.lower() for name in names]
    for chunk in chunks:
        section = chunk.section.lower()
        if any(name in section for name in lowered_names):
            return chunk
    return None


def find_formula_chunk(chunks: list[Chunk]) -> Chunk | None:
    formula_markers = ["=", "argmin", "loss", "objective", "minimize", "maximize", "log p", "\\", "∑", "∇"]
    for chunk in chunks:
        lowered = chunk.text.lower()
        if any(marker in lowered for marker in formula_markers):
            return chunk
    return None


def sentences(text: str, limit: int = 4) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?。！？])\s+", text)
    clean = [part.strip() for part in parts if 24 <= len(part.strip()) <= 420]
    if clean:
        return clean[:limit]
    return [text[:260]] if text else []


def first_meaningful_sentence(text: str) -> str:
    for sentence in sentences(text, limit=8):
        if not sentence.lower().startswith(("figure ", "table ", "copyright", "arxiv")):
            return sentence[:520]
    return re.sub(r"\s+", " ", text).strip()[:520]


def problem_sentence(text: str) -> str:
    candidates = sentences(text, limit=12)
    markers = ["problem", "challenge", "gap", "difficult", "limitations", "however", "lack", "fail", "need"]
    return pick_by_markers(candidates, markers) or first_meaningful_sentence(text)


def architecture_sentence(text: str) -> str:
    candidates = sentences(text, limit=14)
    markers = ["architecture", "module", "encoder", "decoder", "network", "framework", "pipeline", "model consists"]
    return pick_by_markers(candidates, markers)


def formula_sentence(text: str) -> str:
    candidates = sentences(text, limit=14)
    markers = ["loss", "objective", "minimize", "maximize", "optimize", "equation", "=", "log"]
    return pick_by_markers(candidates, markers) or first_meaningful_sentence(text)


def result_sentence(text: str) -> str:
    candidates = sentences(text, limit=14)
    markers = ["outperform", "improve", "achieve", "result", "performance", "accuracy", "success", "better", "higher", "lower"]
    return pick_by_markers(candidates, markers) or first_meaningful_sentence(text)


def limitation_sentence(text: str) -> str:
    candidates = sentences(text, limit=14)
    markers = ["limitation", "future", "fail", "cannot", "less", "sensitive", "error", "assumption", "however"]
    return pick_by_markers(candidates, markers) or first_meaningful_sentence(text)


def pick_by_markers(candidates: list[str], markers: list[str]) -> str:
    for candidate in candidates:
        lowered = candidate.lower()
        if any(marker in lowered for marker in markers):
            return candidate[:520]
    return ""


def infer_specific_title(summary: str, fallback: str) -> str:
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]+|[\u4e00-\u9fff]+", summary)
    if len(words) >= 5:
        return " ".join(words[:9])
    return fallback


def best_quote(text: str, summary: str) -> str:
    summary_terms = set(re.findall(r"[A-Za-z]{4,}", summary.lower()))
    candidates = sentences(text, limit=14)
    if not candidates:
        return text[:360]
    best = max(
        candidates,
        key=lambda sentence: len(summary_terms.intersection(set(re.findall(r"[A-Za-z]{4,}", sentence.lower())))),
    )
    return best[:420]


def extract_keywords(text: str, limit: int = 8) -> list[str]:
    stop = {
        "this",
        "that",
        "with",
        "from",
        "using",
        "based",
        "paper",
        "model",
        "models",
        "method",
        "methods",
        "approach",
        "learning",
        "towards",
        "through",
        "their",
        "these",
        "those",
        "have",
        "been",
    }
    words = [word.lower() for word in re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", text)]
    counts: dict[str, int] = {}
    for word in words:
        if word in stop:
            continue
        counts[word] = counts.get(word, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ranked[:limit]]


def _details_from_chunk(text: str) -> list[str]:
    sentences = [part.strip() for part in text.replace("\n", " ").split(".") if part.strip()]
    details = sentences[1:4]
    return details or [text[:180]]


def _tags_for_type(card_type: str) -> list[str]:
    defaults = {
        "problem": ["problem", "motivation"],
        "method": ["method", "mechanism"],
        "experiment": ["experiment", "evaluation"],
        "result": ["result", "evidence"],
        "limitation": ["limitation", "risk"],
        "future_work": ["future work", "extension"],
    }
    return defaults.get(card_type, ["paper card"])


def _why_it_matters(card_type: str, research_profile: str | None) -> str:
    base = {
        "problem": "It defines the reason this paper exists.",
        "method": "It explains the mechanism that should be reusable in future work.",
        "experiment": "It shows whether the proposed idea survives evaluation.",
        "result": "It captures the evidence the paper uses to support its claims.",
        "limitation": "It marks where future research can improve or challenge the paper.",
        "future_work": "It can become a concrete next-step research direction.",
    }.get(card_type, "It is part of the paper's reusable knowledge structure.")

    if research_profile:
        return f"{base} Profile lens: {research_profile}"
    return base
