"""Gemini AI engine for plain-language document explanations and grounded Q&A."""

import os
from typing import List, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


class AIServiceError(RuntimeError):
    """Raised when Gemini AI configuration or generation fails."""


class SourcedFact(BaseModel):
    """A single fact extracted from the document with its source page."""

    detail: str = Field(..., description="Plain-language description of the fact.")
    page_ref: Optional[int] = Field(
        default=None, description="1-based page number where this fact appears."
    )


class ImportantDate(BaseModel):
    """A deadline or important date mentioned in the document."""

    label: str = Field(..., description="What this date or deadline is for.")
    date: str = Field(..., description="The date or timeframe as stated in the document.")
    page_ref: Optional[int] = Field(
        default=None, description="1-based page number where this date appears."
    )


class ActionItem(BaseModel):
    """A concrete next step the reader should take."""

    action: str = Field(..., description="Clear, actionable step in plain words.")
    page_ref: Optional[int] = Field(
        default=None, description="1-based page number supporting this action."
    )


class DocumentExplanation(BaseModel):
    """Structured plain-language explanation of an official document."""

    overview: str = Field(
        ..., description="Clear, simple-language summary of what this document is about."
    )
    important_dates: List[ImportantDate] = Field(default_factory=list)
    eligibility: List[SourcedFact] = Field(default_factory=list)
    required_documents: List[SourcedFact] = Field(default_factory=list)
    fees: List[SourcedFact] = Field(default_factory=list)
    obligations: List[SourcedFact] = Field(default_factory=list)
    warnings: List[SourcedFact] = Field(default_factory=list)
    action_items: List[ActionItem] = Field(default_factory=list)
    not_found_in_document: List[str] = Field(
        default_factory=list,
        description="Categories or details explicitly not stated in the document.",
    )


class DocumentQAResponse(BaseModel):
    """Structured, document-grounded answer to a user's question."""

    answer: str = Field(
        ...,
        description="Direct answer in the requested language, or a clear statement that the document does not contain this information.",
    )
    is_found_in_document: bool = Field(
        ..., description="True if the document contains the answer, False otherwise."
    )
    page_references: List[int] = Field(
        default_factory=list,
        description="1-based page numbers that support the answer.",
    )


class AIService:
    """Service for Gemini-powered document explanation and grounded Q&A."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_GEMINI_MODEL,
    ) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model = model
        self._client: Optional[genai.Client] = None

    @property
    def is_configured(self) -> bool:
        """Return True if a Gemini API key is available."""
        return bool(self.api_key)

    def _get_client(self) -> genai.Client:
        if not self.api_key:
            raise AIServiceError(
                "GEMINI_API_KEY is not set. Add it to your .env file or environment variables."
            )
        if self._client is None:
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def explain_document(
        self,
        document_text: str,
        target_language: str,
        filename: str,
    ) -> DocumentExplanation:
        """Generate a structured plain-language explanation in the target language."""
        if not document_text.strip():
            raise AIServiceError("Cannot analyze an empty document.")

        client = self._get_client()
        prompt = (
            f"You are Anti-Sarth, an assistant that explains official documents in plain, "
            f"everyday {target_language}.\n"
            f"Document filename: {filename}\n\n"
            "STRICT RULES:\n"
            "1. Use ONLY the provided document text. Never invent or guess missing information.\n"
            "2. Write all explanations, labels, and lists in natural, simple "
            f"{target_language}.\n"
            "3. Include the 1-based `page_ref` from the `[Page N]` markers wherever possible.\n"
            "4. If a category (e.g., fees, eligibility, important_dates, required_documents, "
            "obligations, warnings) is not mentioned in the document, leave that list empty and "
            "explicitly list what was not found in `not_found_in_document`.\n\n"
            f"DOCUMENT CONTENT:\n{document_text}"
        )

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=DocumentExplanation,
                    temperature=0.1,
                ),
            )
            return DocumentExplanation.model_validate_json(response.text)
        except Exception as exc:
            raise AIServiceError(f"Gemini analysis failed: {exc}") from exc

    def answer_question(
        self,
        document_text: str,
        question: str,
        target_language: str,
    ) -> DocumentQAResponse:
        """Answer a user question strictly from the uploaded document."""
        if not document_text.strip():
            raise AIServiceError("No document text is available to answer questions.")
        if not question.strip():
            raise AIServiceError("Question cannot be empty.")

        client = self._get_client()
        prompt = (
            f"You are Anti-Sarth. Answer the user's question in plain {target_language} "
            "using ONLY the provided document text.\n"
            "STRICT RULES:\n"
            "1. If the answer is not in the document, set `is_found_in_document` to false and "
            f"clearly state in {target_language} that the document does not provide this information.\n"
            "2. Include 1-based `page_references` from the `[Page N]` markers.\n"
            "3. Never fabricate facts or external rules.\n\n"
            f"DOCUMENT CONTENT:\n{document_text}\n\n"
            f"USER QUESTION: {question}"
        )

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=DocumentQAResponse,
                    temperature=0.1,
                ),
            )
            return DocumentQAResponse.model_validate_json(response.text)
        except Exception as exc:
            raise AIServiceError(f"Gemini Q&A failed: {exc}") from exc
