"""PDF and DOCX text extraction with spatial multi-column sorting, protected token preservation, and PII redaction."""
from __future__ import annotations

import hashlib
import io
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

import pdfplumber
from docx import Document

from app.core.exceptions import ValidationAppError

PROTECTED_TOKENS = [
    ("C++", "__TOK_CPP__"),
    ("c++", "__TOK_CPP__"),
    ("C#", "__TOK_CSHARP__"),
    ("c#", "__TOK_CSHARP__"),
    ("F#", "__TOK_FSHARP__"),
    ("f#", "__TOK_FSHARP__"),
    (".NET", "__TOK_DOTNET__"),
    (".net", "__TOK_DOTNET__"),
    ("Node.js", "__TOK_NODEJS__"),
    ("node.js", "__TOK_NODEJS__"),
    ("Next.js", "__TOK_NEXTJS__"),
    ("next.js", "__TOK_NEXTJS__"),
    ("Vue.js", "__TOK_VUEJS__"),
    ("vue.js", "__TOK_VUEJS__"),
    ("Express.js", "__TOK_EXPRESSJS__"),
    ("express.js", "__TOK_EXPRESSJS__"),
]

EMAIL_MASK_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_MASK_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,4}\)?[\s.-]?)\d{3,4}[\s.-]?\d{3,4}")
SOCIAL_URL_RE = re.compile(r"https?://(?:www\.)?(?:linkedin\.com/in|github\.com)/[A-Za-z0-9_.-]+", re.I)


@dataclass
class ExtractedDocument:
    text: str
    page_count: int
    ocr_required: bool
    layout_mode: str = "single_column"
    sha256: str = ""
    warning: str | None = None


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def preprocess_text(raw: str) -> str:
    """Normalize Unicode, repair broken line wraps, preserve technical tokens (C++, C#, .NET, Node.js)."""
    if not raw:
        return ""
    text = unicodedata.normalize("NFKC", raw)
    text = text.replace("\u00a0", " ").replace("\u200b", "").replace("\ufeff", "")

    # Sentinel safeguard before punctuation cleanup (Algorithm 6.1)
    for token, sentinel in PROTECTED_TOKENS:
        text = text.replace(token, sentinel)

    # Normalize bullet characters to standard hyphen
    text = re.sub(r"[•●▪▸◦‣–—]", " - ", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Join hyphenated line wraps (e.g., "micro-\nservices" -> "microservices")
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)

    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.split("\n")]
    cleaned: List[str] = []
    blank_run = 0
    for ln in lines:
        if not ln:
            blank_run += 1
            if blank_run <= 1:
                cleaned.append("")
        else:
            blank_run = 0
            cleaned.append(ln)

    restored = "\n".join(cleaned).strip()
    canonical_restore = {
        "__TOK_CPP__": "C++",
        "__TOK_CSHARP__": "C#",
        "__TOK_FSHARP__": "F#",
        "__TOK_DOTNET__": ".NET",
        "__TOK_NODEJS__": "Node.js",
        "__TOK_NEXTJS__": "Next.js",
        "__TOK_VUEJS__": "Vue.js",
        "__TOK_EXPRESSJS__": "Express.js",
    }
    for sentinel, canonical in canonical_restore.items():
        restored = restored.replace(sentinel, canonical)
    return restored


def redact_pii_text(text: str, full_name: str | None = None) -> Tuple[str, Dict[str, int]]:
    """Strip PII (emails, phones, identity URLs, candidate name) prior to embedding."""
    if not text:
        return "", {"emails_redacted": 0, "phones_redacted": 0, "urls_redacted": 0, "names_redacted": 0}
    emails = len(EMAIL_MASK_RE.findall(text))
    out = EMAIL_MASK_RE.sub("[EMAIL]", text)
    urls = len(SOCIAL_URL_RE.findall(out))
    out = SOCIAL_URL_RE.sub("[PROFILE_URL]", out)
    phones = len(PHONE_MASK_RE.findall(out))
    out = PHONE_MASK_RE.sub("[PHONE]", out)
    names = 0
    if full_name and len(full_name.strip()) >= 3:
        pattern = re.compile(re.escape(full_name.strip()), re.I)
        names = len(pattern.findall(out))
        out = pattern.sub("[CANDIDATE]", out)
    return out, {
        "emails_redacted": emails,
        "phones_redacted": phones,
        "urls_redacted": urls,
        "names_redacted": names,
    }


def _words_to_lines(words: List[Dict[str, Any]], y_tolerance: float = 4.0) -> str:
    if not words:
        return ""
    sorted_words = sorted(words, key=lambda w: (round(w["top"] / y_tolerance), w["x0"]))
    lines: List[str] = []
    current_top = sorted_words[0]["top"]
    current_line: List[Dict[str, Any]] = []
    for w in sorted_words:
        if abs(w["top"] - current_top) <= y_tolerance:
            current_line.append(w)
        else:
            current_line.sort(key=lambda item: item["x0"])
            lines.append(" ".join(item["text"] for item in current_line))
            current_line = [w]
            current_top = w["top"]
    if current_line:
        current_line.sort(key=lambda item: item["x0"])
        lines.append(" ".join(item["text"] for item in current_line))
    return "\n".join(lines)


def _extract_page_spatial(page: Any) -> Tuple[str, str]:
    """Detect dual-column PDF layouts via x-coordinate gutter clustering and keep reading order clean."""
    try:
        words = page.extract_words(keep_blank_chars=False, use_text_flow=False) or []
    except Exception:
        words = []

    if len(words) < 12 or not getattr(page, "width", None):
        return (page.extract_text() or ""), "single_column"

    mid_x = float(page.width) * 0.48
    # Check if there is a clean gutter near the horizontal midpoint (few words spanning across mid_x)
    spanning = [w for w in words if w["x0"] < mid_x - 8 and w["x1"] > mid_x + 8]
    left_words = [w for w in words if w["x1"] <= mid_x + 8]
    right_words = [w for w in words if w["x0"] >= mid_x - 8]

    # Dual-column heuristic: plenty of words on both sides and very few lines crossing the middle gutter
    if len(left_words) >= 12 and len(right_words) >= 12 and len(spanning) <= max(2, int(len(words) * 0.04)):
        left_text = _words_to_lines(left_words)
        right_text = _words_to_lines(right_words)
        return f"{left_text}\n\n{right_text}", "dual_column_spatial"

    return (page.extract_text() or ""), "single_column"


def extract_text_from_pdf(data: bytes) -> ExtractedDocument:
    sha256 = compute_sha256(data)
    layout_mode = "single_column"
    try:
        pages_text: List[str] = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            page_count = len(pdf.pages)
            if page_count == 0:
                raise ValidationAppError(
                    "PDF document contains no pages.",
                    error_code="EMPTY_PDF",
                    remediation="Upload a PDF containing your resume text.",
                )
            for page in pdf.pages:
                t, mode = _extract_page_spatial(page)
                if mode == "dual_column_spatial":
                    layout_mode = "dual_column_spatial"
                if t.strip():
                    pages_text.append(t)
    except ValidationAppError:
        raise
    except Exception as exc:
        raise ValidationAppError(
            "Unable to parse PDF file. It may be corrupted or password-protected.",
            error_code="CORRUPTED_PDF",
            remediation="Upload an unencrypted, valid PDF resume.",
        ) from exc

    joined = preprocess_text("\n\n".join(pages_text))
    if len(joined.strip()) < 25:
        return ExtractedDocument(
            text=joined,
            page_count=page_count,
            ocr_required=True,
            layout_mode=layout_mode,
            sha256=sha256,
            warning=(
                "No selectable text was detected in this PDF. It appears to be a scanned "
                "or image-based document. OCR is required before automated analysis."
            ),
        )
    return ExtractedDocument(
        text=joined,
        page_count=page_count,
        ocr_required=False,
        layout_mode=layout_mode,
        sha256=sha256,
    )


def extract_text_from_docx(data: bytes) -> ExtractedDocument:
    sha256 = compute_sha256(data)
    try:
        doc = Document(io.BytesIO(data))
        parts: List[str] = []
        for p in doc.paragraphs:
            if p.text.strip():
                parts.append(p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
    except Exception as exc:
        raise ValidationAppError(
            "Unable to parse DOCX file. It may be corrupted or invalid.",
            error_code="CORRUPTED_DOCX",
            remediation="Re-save your resume as a standard DOCX file and upload again.",
        ) from exc

    joined = preprocess_text("\n".join(parts))
    if len(joined.strip()) < 15:
        return ExtractedDocument(
            text=joined,
            page_count=1,
            ocr_required=True,
            layout_mode="docx_xml",
            sha256=sha256,
            warning="DOCX document contains very little readable text.",
        )
    return ExtractedDocument(
        text=joined,
        page_count=1,
        ocr_required=False,
        layout_mode="docx_xml",
        sha256=sha256,
    )


def extract_document(data: bytes, ext: str) -> ExtractedDocument:
    if ext == ".pdf":
        return extract_text_from_pdf(data)
    if ext == ".docx":
        return extract_text_from_docx(data)
    raise ValidationAppError(f"Unsupported document extension: {ext}")
