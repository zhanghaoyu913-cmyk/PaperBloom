from __future__ import annotations

import re
import sys
from pathlib import Path
from uuid import uuid4

from ..schemas import Chunk, PaperDocument, PaperSection


SECTION_RE = re.compile(
    r"^(?:\d+(?:\.\d+)*\s+)?(abstract|introduction|related work|background|method|methods|approach|model|experiments?|evaluation|results?|discussion|limitations?|conclusion|appendix)\b",
    re.IGNORECASE,
)


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()) + len(text) // 18)


def extract_pdf_document(pdf_path: str | Path, paper_id: str) -> PaperDocument:
    """Extract a structured document from a PDF with a pypdfium2-backed MVP parser."""
    pdf_path = Path(pdf_path)
    pdfium = _import_pdfium()
    document = pdfium.PdfDocument(str(pdf_path))
    pages: list[tuple[int, str]] = []
    for page_index in range(len(document)):
        page = document[page_index]
        textpage = page.get_textpage()
        text = textpage.get_text_range() or ""
        pages.append((page_index + 1, normalize_text(text)))
        try:
            textpage.close()
            page.close()
        except AttributeError:
            pass

    title = infer_title(pdf_path.stem, pages)
    sections = sectionize_pages(pages)
    abstract = next((section.content for section in sections if section.title.lower().startswith("abstract")), "")
    if not abstract and sections:
        abstract = sections[0].content[:1600]

    return PaperDocument(
        paper_id=paper_id,
        title=title,
        authors=[],
        abstract=abstract,
        sections=sections,
    )


def _import_pdfium():
    try:
        import pypdfium2 as pdfium

        return pdfium
    except ImportError:
        workspace_root = Path(__file__).resolve().parents[5]
        vendor_path = workspace_root / "build_resume" / "vendor"
        if vendor_path.exists():
            sys.path.insert(0, str(vendor_path))
            import pypdfium2 as pdfium

            return pdfium
        raise RuntimeError(
            "PDF parser dependency is missing. Install pypdfium2 or run from the bundled workspace that includes build_resume/vendor."
        )


def normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"-\n(?=[a-z])", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def infer_title(fallback: str, pages: list[tuple[int, str]]) -> str:
    first_page = pages[0][1] if pages else ""
    lines = [line.strip() for line in first_page.splitlines() if line.strip()]
    rejected = {"abstract", "introduction", "keywords"}
    for line in lines[:12]:
        cleaned = re.sub(r"\s+", " ", line)
        if len(cleaned) < 8 or cleaned.lower() in rejected:
            continue
        if "@" in cleaned or cleaned.lower().startswith(("arxiv", "doi", "http")):
            continue
        return cleaned[:180]
    return fallback.replace("_", " ").replace("-", " ").title()


def sectionize_pages(pages: list[tuple[int, str]]) -> list[PaperSection]:
    sections: list[PaperSection] = []
    current_title = "Paper Text"
    current_start = pages[0][0] if pages else 1
    current_end = current_start
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        content = "\n".join(current_lines).strip()
        if not content:
            current_lines = []
            return
        sections.append(
            PaperSection(
                section_id=f"sec_{len(sections) + 1:03d}",
                title=clean_section_title(current_title),
                page_start=current_start,
                page_end=current_end,
                content=content,
            )
        )
        current_lines = []

    for page_number, page_text in pages:
        current_end = page_number
        for raw_line in page_text.splitlines():
            line = raw_line.strip()
            if not line:
                if current_lines and current_lines[-1] != "":
                    current_lines.append("")
                continue
            if is_section_heading(line):
                flush()
                current_title = line
                current_start = page_number
                current_end = page_number
            else:
                current_lines.append(line)
    flush()

    if sections:
        return sections

    return [
        PaperSection(
            section_id=f"sec_{index:03d}",
            title=f"Page {page_number}",
            page_start=page_number,
            page_end=page_number,
            content=page_text,
        )
        for index, (page_number, page_text) in enumerate(pages, start=1)
        if page_text
    ]


def is_section_heading(line: str) -> bool:
    if len(line) > 96:
        return False
    if len(line.split()) > 9:
        return False
    return bool(SECTION_RE.match(line))


def clean_section_title(line: str) -> str:
    cleaned = re.sub(r"^\d+(?:\.\d+)*\s+", "", line).strip()
    return cleaned[:80] or "Paper Text"


def sectionize_plain_text(paper_id: str, title: str, text: str) -> PaperDocument:
    """Create a rough paper document from extracted text.

    This is the fallback path for MVP tests. Production parsing should preserve real
    page numbers, figures, tables, and section hierarchy from a PDF parser.
    """
    current_title = "Abstract"
    current_lines: list[str] = []
    sections: list[PaperSection] = []

    def flush() -> None:
        if not current_lines:
            return
        index = len(sections) + 1
        sections.append(
            PaperSection(
                section_id=f"sec_{index:03d}",
                title=current_title,
                page_start=index,
                page_end=index,
                content="\n".join(current_lines).strip(),
            )
        )

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if SECTION_RE.match(line) and current_lines:
            flush()
            current_title = line
            current_lines = []
        else:
            current_lines.append(line)
    flush()

    if not sections:
        sections.append(
            PaperSection(
                section_id="sec_001",
                title="Paper Text",
                page_start=1,
                page_end=1,
                content=text.strip(),
            )
        )

    abstract = sections[0].content[:1200]
    return PaperDocument(paper_id=paper_id, title=title, authors=[], abstract=abstract, sections=sections)


def chunk_sections(document: PaperDocument, target_tokens: int = 900) -> list[Chunk]:
    chunks: list[Chunk] = []
    for section in document.sections:
        paragraphs = [part.strip() for part in section.content.split("\n") if part.strip()]
        buffer: list[str] = []
        token_total = 0

        def emit() -> None:
            nonlocal buffer, token_total
            if not buffer:
                return
            text = "\n".join(buffer)
            chunks.append(
                Chunk(
                    chunk_id=f"chunk_{uuid4().hex[:12]}",
                    paper_id=document.paper_id,
                    section_id=section.section_id,
                    section=section.title,
                    page_start=section.page_start,
                    page_end=section.page_end,
                    text=text,
                    token_count=estimate_tokens(text),
                )
            )
            buffer = []
            token_total = 0

        for paragraph in paragraphs:
            paragraph_tokens = estimate_tokens(paragraph)
            if buffer and token_total + paragraph_tokens > target_tokens:
                emit()
            buffer.append(paragraph)
            token_total += paragraph_tokens
        emit()

    return chunks
