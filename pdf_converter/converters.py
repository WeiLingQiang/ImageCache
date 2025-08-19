from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Union
import io

import fitz  # PyMuPDF
from docx import Document


PathLike = Union[str, Path]


def _to_path(path: PathLike) -> Path:
    return path if isinstance(path, Path) else Path(path)


def _ensure_parent_dir(path: Path) -> None:
    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)


def pdf_to_text(pdf_path: PathLike, output_path: Optional[PathLike] = None, join_with: str = "\n\n") -> Union[str, Path]:
    """Extract plain text from a PDF.

    If output_path is provided, writes to file and returns Path. Otherwise returns the text string.
    """
    pdf_path = _to_path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    with fitz.open(pdf_path) as doc:
        page_texts: List[str] = []
        for page in doc:
            page_texts.append(page.get_text("text"))
        text_content = join_with.join(page_texts)

    if output_path is None:
        return text_content

    out_path = _to_path(output_path)
    _ensure_parent_dir(out_path)
    out_path.write_text(text_content, encoding="utf-8")
    return out_path


def pdf_to_html(pdf_path: PathLike, output_path: PathLike) -> Path:
    """Render PDF as a single HTML file using PyMuPDF's HTML extraction.

    Note: This produces text-focused HTML. Complex vector graphics/layouts may not be preserved perfectly.
    """
    pdf_path = _to_path(pdf_path)
    out_path = _to_path(output_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    with fitz.open(pdf_path) as doc:
        html_parts: List[str] = []
        for page in doc:
            html_parts.append(page.get_text("html"))
        combined = "\n".join(html_parts)

    html = (
        "<!DOCTYPE html>\n"
        "<html lang=\"zh-CN\">\n"
        "<head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        f"<title>{pdf_path.stem}</title>"
        "</head>\n<body>\n"
        f"{combined}\n"
        "</body>\n</html>\n"
    )

    _ensure_parent_dir(out_path)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def pdf_to_docx(pdf_path: PathLike, output_path: PathLike) -> Path:
    """Convert PDF to a DOCX by extracting text per page.

    This preserves textual content with page breaks. Rich layout and images are not preserved.
    """
    pdf_path = _to_path(pdf_path)
    out_path = _to_path(output_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    document = Document()
    document.core_properties.title = pdf_path.stem

    with fitz.open(pdf_path) as doc:
        for page_index, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                for line in text.splitlines():
                    document.add_paragraph(line)
            else:
                document.add_paragraph(" ")
            if page_index < doc.page_count:
                document.add_page_break()

    _ensure_parent_dir(out_path)
    document.save(out_path.as_posix())
    return out_path


def pdf_to_images(
    pdf_path: PathLike,
    output_dir: PathLike,
    dpi: int = 144,
    image_format: str = "png",
    filename_pattern: str = "page_{:03d}"
) -> List[Path]:
    """Render each page of the PDF to an image file.

    Returns list of file paths (one per page). image_format can be 'png' or 'jpg'.
    """
    pdf_path = _to_path(pdf_path)
    out_dir = _to_path(output_dir)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    out_dir.mkdir(parents=True, exist_ok=True)
    image_format = image_format.lower()
    if image_format not in {"png", "jpg", "jpeg"}:
        raise ValueError("image_format must be 'png', 'jpg', or 'jpeg'")

    saved_paths: List[Path] = []
    zoom = dpi / 72.0
    matrix = fitz.Matrix(zoom, zoom)

    with fitz.open(pdf_path) as doc:
        for page_index, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            filename = f"{filename_pattern.format(page_index)}.{image_format if image_format != 'jpeg' else 'jpg'}"
            target_path = out_dir / filename
            pix.save(target_path.as_posix())
            saved_paths.append(target_path)

    return saved_paths

