"""Anti-Sarth — Understand official documents. Take the right action."""

import streamlit as st

from services.ai_service import AIService
from services.document_service import DocumentService
from src.components import render_top_nav
from src.config import APP_NAME, APP_TAGLINE
from src.pages import (
    render_ask_page,
    render_home_page,
    render_my_documents_page,
    render_settings_page,
    render_understand_page,
)
from src.state import init_session_state
from src.styles import inject_custom_css


def main() -> None:
    """Configure and render the Anti-Sarth Streamlit application."""
    st.set_page_config(
        page_title=f"{APP_NAME} · {APP_TAGLINE}",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    inject_custom_css()
    init_session_state()

    doc_service = DocumentService()
    ai_service = AIService()

    render_top_nav()

    active_page = st.session_state.active_page
    if active_page == "Home":
        render_home_page()
    elif active_page == "Understand Document":
        render_understand_page(doc_service=doc_service, ai_service=ai_service)
    elif active_page == "Ask AI":
        render_ask_page(ai_service=ai_service)
    elif active_page == "My Documents":
        render_my_documents_page()
    elif active_page == "Settings":
        render_settings_page()


if __name__ == "__main__":
    main()
