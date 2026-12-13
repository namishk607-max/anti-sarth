"""Page views for Anti-Sarth: Overview, Understand a Document, and Ask Questions."""

import html
import streamlit as st

from services.ai_service import AIService, AIServiceError
from services.document_service import DocumentService, DocumentValidationError
from src.components import (
    render_document_badge,
    render_empty_state,
    render_explanation_cards,
    render_language_selector,
    render_milestone_notice,
)
from src.config import LANGUAGES
from src.state import clear_document_state, set_page


def render_overview_page() -> None:
    """Render the landing page with hero, value propositions, and language support."""
    st.markdown(
        """
        <div class="as-hero">
            <div class="as-badge">
                <span class="as-badge-dot"></span>
                <span>PLAIN-LANGUAGE OFFICIAL DOCUMENT COMPANION</span>
            </div>
            <h1 class="as-hero-title">
                Understand official documents.<br/>
                <span class="as-gradient-text">Take the right action.</span>
            </h1>
            <p class="as-hero-desc">
                Government notices, legal letters, bank statements, and compliance forms shouldn't
                require a translator or a lawyer just to know what they mean. Anti-Sarth turns dense
                official paperwork into clear, actionable guidance in English, हिन्दी, and ਪੰਜਾਬੀ.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta_col1, cta_col2, _ = st.columns([1.2, 1.1, 2.2])
    with cta_col1:
        if st.button("Understand a Document →", type="primary", use_container_width=True):
            set_page("Understand a Document")
            st.rerun()
    with cta_col2:
        if st.button("Ask Questions", use_container_width=True):
            set_page("Ask Questions")
            st.rerun()

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">01 · CLARITY</div>
                <div class="as-card-title">Plain-Word Explanations</div>
                <div class="as-card-body">
                    Strips away bureaucratic and legal jargon so you immediately grasp what the
                    document is saying and why it matters to you.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">02 · MULTILINGUAL</div>
                <div class="as-card-title">Your Own Language</div>
                <div class="as-card-body">
                    Switch seamlessly between English, Hindi (हिन्दी), and Punjabi (ਪੰਜਾਬੀ)
                    with culturally natural, everyday phrasing.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">03 · ACTIONABLE</div>
                <div class="as-card-title">Deadlines & Next Steps</div>
                <div class="as-card-body">
                    Highlights critical dates, required documents, and exact next actions so
                    nothing important slips through the cracks.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    lang_cards = st.columns(3)
    for idx, (lang_name, info) in enumerate(LANGUAGES.items()):
        with lang_cards[idx]:
            st.markdown(
                f"""
                <div class="as-card" style="padding: 1.05rem 1.25rem;">
                    <div class="as-card-kicker">SUPPORTED · {info['code'].upper()}</div>
                    <div class="as-card-title" style="margin-bottom: 0.2rem;">{lang_name} ({info['native']})</div>
                    <div class="as-card-body">{info['description']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_understand_page(doc_service: DocumentService, ai_service: AIService) -> None:
    """Render the document upload dropzone and workspace layout."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">DOCUMENT WORKSPACE</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">Understand a Document</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Upload an official notice, form, or letter and choose your preferred language.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([1.05, 1.35], gap="large")

    with left_col:
        st.markdown('<div class="as-card">', unsafe_allow_html=True)
        st.markdown('<div class="as-card-kicker">STEP 1 · UPLOAD & LANGUAGE</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drop your official document here",
            type=list(doc_service.SUPPORTED_EXTENSIONS),
            help="Supported formats: PDF, PNG, JPG, JPEG, TXT",
        )

        if uploaded_file is not None:
            current_meta = st.session_state.document_meta
            if current_meta is None or current_meta.filename != uploaded_file.name or current_meta.size_bytes != uploaded_file.size:
                try:
                    file_bytes = uploaded_file.getvalue()
                    processed = doc_service.process_bytes(
                        filename=uploaded_file.name,
                        file_bytes=file_bytes,
                        mime_type=uploaded_file.type or "application/octet-stream",
                    )
                    st.session_state.document_meta = doc_service.inspect_upload(uploaded_file)
                    st.session_state.processed_document = processed
                    st.session_state.document_explanation = None
                    st.session_state.qa_history = []
                except DocumentValidationError as exc:
                    st.error(str(exc))

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        selected_lang = render_language_selector(compact=False)

        if st.session_state.document_meta is not None:
            st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
            render_document_badge(st.session_state.document_meta)
            processed = st.session_state.processed_document
            if processed is not None:
                st.caption(
                    f"Pages: {processed.page_count} · Extraction: {processed.extraction_method}"
                )
                if processed.warning:
                    st.warning(processed.warning)

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                explain_clicked = st.button(
                    "Explain Document ✦",
                    type="primary",
                    use_container_width=True,
                    disabled=processed is None or not processed.has_text,
                )
            with btn_col2:
                if st.button("Clear Document", use_container_width=True):
                    clear_document_state()
                    st.rerun()

            if explain_clicked and processed is not None and processed.has_text:
                with st.spinner(f"Analyzing document in {selected_lang} with Gemini..."):
                    try:
                        explanation = ai_service.explain_document(
                            document_text=processed.full_text_with_pages,
                            target_language=selected_lang,
                            filename=processed.filename,
                        )
                        st.session_state.document_explanation = explanation
                        st.session_state.explanation_language = selected_lang
                    except AIServiceError as exc:
                        st.error(str(exc))

        st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        meta = st.session_state.document_meta
        explanation = st.session_state.document_explanation
        if meta is None:
            render_empty_state(
                title="Upload a document to stage your workspace",
                description=(
                    "Once you drop a PDF, image, or text file on the left, your workspace "
                    "will extract its text and prepare plain-language analysis."
                ),
                action_label="Go to Ask Questions",
                target_page="Ask Questions",
            )
        elif explanation is not None:
            render_explanation_cards(
                explanation=explanation,
                target_language=st.session_state.explanation_language or selected_lang,
            )
        else:
            st.markdown('<div class="as-card">', unsafe_allow_html=True)
            st.markdown(
                f'<div class="as-card-kicker">STEP 2 · READY FOR ANALYSIS ({selected_lang.upper()})</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="as-card-title">{html.escape(meta.filename)} is staged</div>',
                unsafe_allow_html=True,
            )
            if not ai_service.is_configured:
                render_milestone_notice(
                    "Gemini API Key Required",
                    "Set GEMINI_API_KEY in your .env file or environment variables, then click 'Explain Document ✦' on the left.",
                )
            else:
                render_milestone_notice(
                    "Click 'Explain Document ✦' to Analyze",
                    f"Your document has been extracted. Click 'Explain Document ✦' on the left to generate a plain-language breakdown in {selected_lang}.",
                )
            st.markdown("</div>", unsafe_allow_html=True)


def render_ask_page(ai_service: AIService) -> None:
    """Render the interactive Q&A workspace."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">DOCUMENT Q&amp;A</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">Ask Questions</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Ask specific follow-up questions about your staged document in your chosen language.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    meta = st.session_state.document_meta
    processed = st.session_state.processed_document
    if meta is None or processed is None:
        render_empty_state(
            title="No document staged for Q&A yet",
            description=(
                "Upload an official document in 'Understand a Document' first, then return "
                "here to ask questions about deadlines, terms, or required actions."
            ),
            action_label="Upload a Document →",
            target_page="Understand a Document",
        )
        return

    render_document_badge(meta)
    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    if not processed.has_text:
        st.warning("No readable text was extracted from this document, so Q&A is unavailable.")
        return

    with st.form("qa_form", clear_on_submit=True):
        question = st.text_input(
            "Ask a question about this document",
            placeholder="e.g., What is the last date to respond, and which form do I need?",
        )
        submitted = st.form_submit_button("Ask Anti-Sarth", type="primary")

    if submitted and question.strip():
        target_lang = st.session_state.selected_language
        with st.spinner(f"Searching document and answering in {target_lang}..."):
            try:
                qa_result = ai_service.answer_question(
                    document_text=processed.full_text_with_pages,
                    question=question.strip(),
                    target_language=target_lang,
                )
                st.session_state.qa_history.insert(
                    0,
                    {
                        "question": question.strip(),
                        "answer": qa_result.answer,
                        "is_found": qa_result.is_found_in_document,
                        "pages": qa_result.page_references,
                    },
                )
            except AIServiceError as exc:
                st.error(str(exc))

    if not st.session_state.qa_history:
        if not ai_service.is_configured:
            render_milestone_notice(
                "Gemini API Key Required",
                "Set GEMINI_API_KEY in your .env file or environment variables to ask questions about this document.",
            )
        else:
            render_milestone_notice(
                "Ready for Grounded Q&A",
                f"Ask any question above. Anti-Sarth will answer strictly from '{meta.filename}' in {st.session_state.selected_language} with page references.",
            )
    else:
        for item in st.session_state.qa_history:
            safe_q = html.escape(item["question"])
            safe_a = html.escape(item["answer"])
            pages = item.get("pages") or []
            page_str = ", ".join(f"Page {p}" for p in pages) if pages else "No page cited"
            status_label = "FOUND IN DOCUMENT" if item.get("is_found") else "NOT FOUND IN DOCUMENT"
            st.markdown(
                f"""
                <div class="as-card" style="margin-bottom: 0.9rem;">
                    <div class="as-card-kicker">QUESTION · {status_label} · {html.escape(page_str)}</div>
                    <div class="as-card-title" style="margin-bottom: 0.5rem;">{safe_q}</div>
                    <div class="as-card-body" style="color: var(--text-primary);">{safe_a}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
