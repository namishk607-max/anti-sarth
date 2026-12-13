"""Session state initialization and management for Anti-Sarth."""

import streamlit as st

from src.config import DEFAULT_LANGUAGE, NAV_PAGES


def init_session_state() -> None:
    """Initialize required Streamlit session state keys."""
    if "active_page" not in st.session_state:
        st.session_state.active_page = NAV_PAGES[0]

    if "selected_language" not in st.session_state:
        st.session_state.selected_language = DEFAULT_LANGUAGE

    if "document_meta" not in st.session_state:
        st.session_state.document_meta = None

    if "processed_document" not in st.session_state:
        st.session_state.processed_document = None

    if "document_explanation" not in st.session_state:
        st.session_state.document_explanation = None

    if "explanation_language" not in st.session_state:
        st.session_state.explanation_language = None

    if "qa_history" not in st.session_state:
        st.session_state.qa_history = []

    if "recent_documents" not in st.session_state:
        st.session_state.recent_documents = []


def clear_document_state() -> None:
    """Reset active document state while preserving session history."""
    st.session_state.document_meta = None
    st.session_state.processed_document = None
    st.session_state.document_explanation = None
    st.session_state.explanation_language = None
    st.session_state.qa_history = []


def set_page(page_name: str) -> None:
    """Navigate to a valid page."""
    if page_name in NAV_PAGES:
        st.session_state.active_page = page_name
