"""Document ingestion, validation, PDF extraction, and OCR service."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import List, Optional

import fitz  # PyMuPDF
from PIL import Image

try:
    import pytesseract
    from pytesseract import TesseractNotFoundError
except ImportError:  # pragma: no cover
    pytesseract = None
    TesseractNotFoundError = Exception


MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB


class DocumentValidationError(ValueError):
    """Raised when an uploaded document fails type or size validation."""


@dataclass(frozen=True)
class DocumentMetadata:
    """Normalized metadata for an uploaded official document."""

    filename: str
    file_type: str
    size_bytes: int
    size_display: str
    status: str = "Ready"


@dataclass(frozen=True)
class ExtractedPage:
    """Text extracted from a single document page."""

    page_number: int
    text: str


@dataclass(frozen=True)
class ProcessedDocument:
    """Result of validating and extracting text from an uploaded document."""

    filename: str
    file_type: str
    size_bytes: int
    size_display: str
    page_count: int
    pages: List[ExtractedPage]
    is_scanned: bool = False
    extraction_method: str = "pymupdf"
    warning: Optional[str] = None

    @property
    def has_text(self) -> bool:
        return any(page.text.strip() for page in self.pages)

    @property
    def full_text_with_pages(self) -> str:
        """Format extracted text with explicit page markers for grounded AI prompts."""
        chunks = []
        for page in self.pages:
            cleaned = page.text.strip()
            if cleaned:
                chunks.append(f"[Page {page.page_number}]\n{cleaned}")
        return "\n\n".join(chunks)


def format_file_size(size_bytes: int) -> str:
    """Format byte count into a human-readable string."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.2f} MB"


class DocumentService:
    """Service for validating and extracting text from PDFs, images, and text files."""

    SUPPORTED_EXTENSIONS = ("pdf", "png", "jpg", "jpeg", "txt")

    def validate_file(self, filename: str, size_bytes: int) -> str:
        """Validate file extension and size, returning the normalized extension."""
        ext = Path(filename).suffix.lower().lstrip(".")
        if ext not in self.SUPPORTED_EXTENSIONS:
            supported = ", ".join(e.upper() for e in self.SUPPORTED_EXTENSIONS)
            raise DocumentValidationError(
                f"Unsupported file type '.{ext or 'unknown'}'. Supported formats: {supported}."
            )
        if size_bytes <= 0:
            raise DocumentValidationError("The uploaded file is empty (0 bytes).")
        if size_bytes > MAX_FILE_SIZE_BYTES:
            raise DocumentValidationError(
                f"File size ({format_file_size(size_bytes)}) exceeds the 15 MB limit."
            )
        return ext

    def inspect_upload(self, uploaded_file: Optional[object]) -> Optional[DocumentMetadata]:
        """Extract basic metadata from a Streamlit UploadedFile."""
        if uploaded_file is None:
            return None

        name = getattr(uploaded_file, "name", "unknown")
        mime_type = getattr(uploaded_file, "type", "") or "application/octet-stream"
        size_bytes = getattr(uploaded_file, "size", 0) or 0

        return DocumentMetadata(
            filename=name,
            file_type=mime_type,
            size_bytes=size_bytes,
            size_display=format_file_size(size_bytes),
        )

    def process_bytes(
        self,
        filename: str,
        file_bytes: bytes,
        mime_type: str = "application/octet-stream",
    ) -> ProcessedDocument:
        """Validate and extract page-numbered text from raw file bytes."""
        size_bytes = len(file_bytes)
        ext = self.validate_file(filename, size_bytes)
        size_display = format_file_size(size_bytes)

        if ext == "pdf":
            return self._extract_pdf(filename, file_bytes, mime_type, size_bytes, size_display)
        if ext in ("png", "jpg", "jpeg"):
            return self._extract_image(filename, file_bytes, mime_type, size_bytes, size_display)
        return self._extract_text(filename, file_bytes, mime_type, size_bytes, size_display)

    def _extract_pdf(
        self,
        filename: str,
        file_bytes: bytes,
        mime_type: str,
        size_bytes: int,
        size_display: str,
    ) -> ProcessedDocument:
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
        except Exception as exc:
            raise DocumentValidationError(f"Could not open PDF '{filename}': {exc}") from exc

        try:
            if doc.page_count == 0:
                return ProcessedDocument(
                    filename=filename,
                    file_type=mime_type,
                    size_bytes=size_bytes,
                    size_display=size_display,
                    page_count=0,
                    pages=[],
                    warning="This PDF has 0 pages.",
                )

            pages: List[ExtractedPage] = []
            for idx in range(doc.page_count):
                page = doc.load_page(idx)
                text = page.get_text("text") or ""
                pages.append(ExtractedPage(page_number=idx + 1, text=text.strip()))

            if any(p.text for p in pages):
                return ProcessedDocument(
                    filename=filename,
                    file_type=mime_type,
                    size_bytes=size_bytes,
                    size_display=size_display,
                    page_count=doc.page_count,
                    pages=pages,
                    is_scanned=False,
                    extraction_method="pymupdf",
                )

            # Scanned PDF fallback: try OCR on rendered pages if Tesseract is available
            ocr_pages, ocr_warning = self._ocr_pdf_pages(doc)
            return ProcessedDocument(
                filename=filename,
                file_type=mime_type,
                size_bytes=size_bytes,
                size_display=size_display,
                page_count=doc.page_count,
                pages=ocr_pages,
                is_scanned=True,
                extraction_method="tesseract-ocr" if any(p.text for p in ocr_pages) else "none",
                warning=ocr_warning,
            )
        finally:
            doc.close()

    def _ocr_pdf_pages(self, doc: fitz.Document) -> tuple[List[ExtractedPage], Optional[str]]:
        if pytesseract is None:
            return [], (
                "This appears to be a scanned PDF with no embedded text, and pytesseract is not available."
            )

        ocr_pages: List[ExtractedPage] = []
        try:
            for idx in range(doc.page_count):
                page = doc.load_page(idx)
                pix = page.get_pixmap(dpi=200)
                img = Image.open(BytesIO(pix.tobytes("png")))
                text = pytesseract.image_to_string(img) or ""
                ocr_pages.append(ExtractedPage(page_number=idx + 1, text=text.strip()))
        except TesseractNotFoundError:
            return [], (
                "This appears to be a scanned PDF with no embedded text. "
                "Tesseract OCR is not installed on this system, so scanned pages cannot be read."
            )
        except Exception as exc:
            return [], f"OCR failed on scanned PDF: {exc}"

        if not any(p.text for p in ocr_pages):
            return ocr_pages, "No readable text was detected in this scanned PDF."
        return ocr_pages, None

    def _extract_image(
        self,
        filename: str,
        file_bytes: bytes,
        mime_type: str,
        size_bytes: int,
        size_display: str,
    ) -> ProcessedDocument:
        try:
            img = Image.open(BytesIO(file_bytes))
        except Exception as exc:
            raise DocumentValidationError(f"Could not open image '{filename}': {exc}") from exc

        if pytesseract is None:
            return ProcessedDocument(
                filename=filename,
                file_type=mime_type,
                size_bytes=size_bytes,
                size_display=size_display,
                page_count=1,
                pages=[],
                is_scanned=True,
                extraction_method="none",
                warning="pytesseract is not installed, so image OCR is unavailable.",
            )

        try:
            text = (pytesseract.image_to_string(img) or "").strip()
        except TesseractNotFoundError:
            return ProcessedDocument(
                filename=filename,
                file_type=mime_type,
                size_bytes=size_bytes,
                size_display=size_display,
                page_count=1,
                pages=[],
                is_scanned=True,
                extraction_method="none",
                warning="Tesseract OCR binary is not installed on this system.",
            )

        warning = None if text else "No readable text was detected in this image."
        return ProcessedDocument(
            filename=filename,
            file_type=mime_type,
            size_bytes=size_bytes,
            size_display=size_display,
            page_count=1,
            pages=[ExtractedPage(page_number=1, text=text)] if text else [],
            is_scanned=True,
            extraction_method="tesseract-ocr",
            warning=warning,
        )

    def _extract_text(
        self,
        filename: str,
        file_bytes: bytes,
        mime_type: str,
        size_bytes: int,
        size_display: str,
    ) -> ProcessedDocument:
        text = file_bytes.decode("utf-8", errors="replace").strip()
        warning = None if text else "The uploaded text file contains no readable content."
        return ProcessedDocument(
            filename=filename,
            file_type=mime_type,
            size_bytes=size_bytes,
            size_display=size_display,
            page_count=1,
            pages=[ExtractedPage(page_number=1, text=text)] if text else [],
            is_scanned=False,
            extraction_method="plain-text",
            warning=warning,
        )
