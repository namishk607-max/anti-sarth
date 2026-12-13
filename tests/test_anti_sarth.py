"""Tests for Anti-Sarth document processing, validation, and AI schemas."""

import fitz
import pytest

from services.ai_service import (
    AIService,
    AIServiceError,
    DocumentExplanation,
    DocumentQAResponse,
)
from services.document_service import (
    MAX_FILE_SIZE_BYTES,
    DocumentService,
    DocumentValidationError,
)


def _make_pdf_bytes(pages_text: list[str]) -> bytes:
    """Create an in-memory PDF with the given text per page."""
    doc = fitz.open()
    for text in pages_text:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def test_pdf_extraction_preserves_page_numbers() -> None:
    service = DocumentService()
    pdf_bytes = _make_pdf_bytes(["Notice from Municipal Office", "Submit form by 30 June"])

    result = service.process_bytes("notice.pdf", pdf_bytes, "application/pdf")

    assert result.page_count == 2
    assert result.has_text is True
    assert result.extraction_method == "pymupdf"
    assert result.pages[0].page_number == 1
    assert "Municipal Office" in result.pages[0].text
    assert result.pages[1].page_number == 2
    assert "30 June" in result.pages[1].text
    assert "[Page 1]" in result.full_text_with_pages
    assert "[Page 2]" in result.full_text_with_pages


def test_scanned_pdf_handled_gracefully() -> None:
    service = DocumentService()
    pdf_bytes = _make_pdf_bytes([""])

    result = service.process_bytes("scanned.pdf", pdf_bytes, "application/pdf")

    assert result.page_count == 1
    assert result.is_scanned is True


def test_file_validation_rejects_invalid_inputs() -> None:
    service = DocumentService()

    with pytest.raises(DocumentValidationError, match="Unsupported file type"):
        service.validate_file("malware.exe", 100)

    with pytest.raises(DocumentValidationError, match="empty"):
        service.validate_file("empty.pdf", 0)

    with pytest.raises(DocumentValidationError, match="15 MB"):
        service.validate_file("huge.pdf", MAX_FILE_SIZE_BYTES + 1)


def test_structured_ai_schemas_validate_json() -> None:
    explanation_json = """
    {
        "overview": "This is a property tax notice.",
        "important_dates": [{"label": "Due Date", "date": "31 March 2026", "page_ref": 1}],
        "eligibility": [],
        "required_documents": [{"detail": "Property ID receipt", "page_ref": 2}],
        "fees": [{"detail": "INR 1,200 annual tax", "page_ref": 1}],
        "obligations": [],
        "warnings": [{"detail": "2% monthly penalty after due date", "page_ref": 2}],
        "action_items": [{"action": "Pay online before 31 March 2026", "page_ref": 1}],
        "not_found_in_document": ["Eligibility criteria"]
    }
    """
    parsed = DocumentExplanation.model_validate_json(explanation_json)
    assert parsed.overview == "This is a property tax notice."
    assert parsed.important_dates[0].page_ref == 1
    assert parsed.not_found_in_document == ["Eligibility criteria"]

    qa_json = """
    {
        "answer": "The due date is 31 March 2026.",
        "is_found_in_document": true,
        "page_references": [1]
    }
    """
    qa_parsed = DocumentQAResponse.model_validate_json(qa_json)
    assert qa_parsed.is_found_in_document is True
    assert qa_parsed.page_references == [1]


def test_ai_service_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    ai = AIService(api_key="")
    assert ai.is_configured is False
    with pytest.raises(AIServiceError, match="GEMINI_API_KEY"):
        ai.explain_document("[Page 1]\nSample text", "English", "sample.pdf")
