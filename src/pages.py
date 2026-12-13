"""Page views for Anti-Sarth: Home, Understand Document, Ask AI, My Documents, Settings."""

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
from src.config import APP_NAME, APP_TAGLINE, LANGUAGES
from src.state import clear_document_state, set_page


def render_home_page() -> None:
    """Render the Home page with product intro, Upload CTA, and genuine recent docs."""
    st.markdown(
        """
        <div class="as-hero">
            <div class="as-badge">
                <span class="as-badge-dot"></span>
                <span>PLAIN-LANGUAGE DOCUMENT INTELLIGENCE</span>
            </div>
            <h1 class="as-hero-title">
                Understand official documents.<br/>
                <span class="as-gradient-text">Take the right action.</span>
            </h1>
            <p class="as-hero-desc">
                Government notices, legal letters, bank statements, and compliance forms shouldn't
                require a translator or a lawyer just to know what they mean. Anti-Sarth turns dense
                official paperwork into clear, grounded guidance in English, हिन्दी, and ਪੰਜਾਬੀ.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta_col1, cta_col2, _ = st.columns([1.25, 1.0, 2.25])
    with cta_col1:
        if st.button("Upload Document →", type="primary", use_container_width=True):
            set_page("Understand Document")
            st.rerun()
    with cta_col2:
        if st.button("Ask AI", use_container_width=True):
            set_page("Ask AI")
            st.rerun()

    st.markdown("<div style='height: 1.4rem;'></div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">STEP 01 · UPLOAD</div>
                <div class="as-card-title">Drop Any Official Document</div>
                <div class="as-card-body">
                    Upload a PDF, scanned image, or text file. Anti-Sarth extracts text
                    page-by-page so every fact stays traceable.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">STEP 02 · EXPLAIN</div>
                <div class="as-card-title">Read in Your Own Language</div>
                <div class="as-card-body">
                    Get a plain-language summary, deadlines, fees, and a numbered action
                    checklist in English, हिन्दी, or ਪੰਜਾਬੀ.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="as-card">
                <div class="as-card-kicker">STEP 03 · VERIFY</div>
                <div class="as-card-title">Ask Grounded Questions</div>
                <div class="as-card-body">
                    Ask follow-up questions answered strictly from your document with exact
                    page references—never invented facts.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    recent = st.session_state.recent_documents
    if recent:
        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        st.markdown(
            "<div class='as-card-kicker' style='margin-bottom: 0.6rem;'>RECENTLY ANALYZED IN THIS SESSION</div>",
            unsafe_allow_html=True,
        )
        for idx, item in enumerate(recent[:3]):
            r_col1, r_col2 = st.columns([3.5, 1.0])
            with r_col1:
                st.markdown(
                    f"""
                    <div class="as-mono-meta" style="margin-bottom: 0.5rem;">
                        <strong>{html.escape(item['meta'].filename)}</strong>
                        &nbsp;·&nbsp; {html.escape(item['language'])}
                        &nbsp;·&nbsp; {item['processed'].page_count} page(s)
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with r_col2:
                if st.button("Open", key=f"home_open_{idx}", use_container_width=True):
                    st.session_state.document_meta = item["meta"]
                    st.session_state.processed_document = item["processed"]
                    st.session_state.document_explanation = item["explanation"]
                    st.session_state.explanation_language = item["language"]
                    st.session_state.selected_language = item["language"]
                    set_page("Understand Document")
                    st.rerun()


def render_understand_page(doc_service: DocumentService, ai_service: AIService) -> None:
    """Render the document upload, preview, and AI explanation workspace."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">DOCUMENT WORKSPACE</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">Understand Document</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Upload an official notice, form, or letter and generate a plain-language breakdown.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([1.0, 1.45], gap="large")

    with left_col:
        st.markdown('<div class="as-card">', unsafe_allow_html=True)
        st.markdown('<div class="as-card-kicker">DOCUMENT &amp; LANGUAGE</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Drop your official document here",
            type=list(doc_service.SUPPORTED_EXTENSIONS),
            help="Supported formats: PDF, PNG, JPG, JPEG, TXT (max 15 MB)",
        )

        if uploaded_file is not None:
            current_meta = st.session_state.document_meta
            if (
                current_meta is None
                or current_meta.filename != uploaded_file.name
                or current_meta.size_bytes != uploaded_file.size
            ):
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
                if processed.has_text:
                    preview_text = processed.full_text_with_pages[:1200]
                    if len(processed.full_text_with_pages) > 1200:
                        preview_text += "\n..."
                    with st.expander("Document Text Preview", expanded=False):
                        st.markdown(
                            f'<div class="as-doc-preview">{html.escape(preview_text)}</div>',
                            unsafe_allow_html=True,
                        )

            st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
            has_explanation = st.session_state.document_explanation is not None
            action_label = "Re-analyze ✦" if has_explanation else "Explain Document ✦"
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                explain_clicked = st.button(
                    action_label,
                    type="primary",
                    use_container_width=True,
                    disabled=processed is None or not processed.has_text,
                )
            with btn_col2:
                if st.button("Clear Document", use_container_width=True):
                    clear_document_state()
                    st.rerun()

            if explain_clicked and processed is not None and processed.has_text:
                with st.spinner(f"Analyzing document in {selected_lang}..."):
                    try:
                        explanation = ai_service.explain_document(
                            document_text=processed.full_text_with_pages,
                            target_language=selected_lang,
                            filename=processed.filename,
                        )
                        st.session_state.document_explanation = explanation
                        st.session_state.explanation_language = selected_lang
                        # Record in session history (deduplicate by filename + language)
                        entry = {
                            "meta": st.session_state.document_meta,
                            "processed": processed,
                            "explanation": explanation,
                            "language": selected_lang,
                        }
                        st.session_state.recent_documents = [
                            entry,
                            *[
                                d
                                for d in st.session_state.recent_documents
                                if not (
                                    d["meta"].filename == processed.filename
                                    and d["language"] == selected_lang
                                )
                            ],
                        ]
                        st.success(f"Analysis complete in {selected_lang}.")
                    except AIServiceError as exc:
                        st.error(str(exc))

        st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        meta = st.session_state.document_meta
        explanation = st.session_state.document_explanation
        if meta is None:
            render_empty_state(
                title="Upload a document to begin",
                description=(
                    "Drop a PDF, image, or text file on the left. Anti-Sarth will extract its "
                    "text and explain what it means in plain words."
                ),
                action_label="Go to Ask AI",
                target_page="Ask AI",
            )
        elif explanation is not None:
            render_explanation_cards(
                explanation=explanation,
                target_language=st.session_state.explanation_language or selected_lang,
            )
        else:
            st.markdown('<div class="as-card">', unsafe_allow_html=True)
            st.markdown(
                f'<div class="as-card-kicker">READY FOR ANALYSIS · {selected_lang.upper()}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="as-card-title">{html.escape(meta.filename)} is staged</div>',
                unsafe_allow_html=True,
            )
            if not ai_service.is_configured:
                render_milestone_notice(
                    "Configuration Needed",
                    "Please configure GEMINI_API_KEY in your environment to run AI document analysis.",
                )
            else:
                render_milestone_notice(
                    "Click 'Explain Document ✦' to Analyze",
                    f"Your document is ready. Click 'Explain Document ✦' on the left to generate a structured breakdown in {selected_lang}.",
                )
            st.markdown("</div>", unsafe_allow_html=True)


def _suggested_questions_for_doc() -> list[str]:
    """Return suggested questions grounded in the staged document."""
    explanation = st.session_state.document_explanation
    suggestions = []
    if explanation is not None:
        if explanation.important_dates:
            suggestions.append("What are the exact deadlines mentioned in this document?")
        if explanation.required_documents:
            suggestions.append("Which documents do I need to submit?")
        if explanation.fees:
            suggestions.append("What fees or payments are required?")
    if not suggestions:
        suggestions = [
            "What is the main purpose of this document?",
            "Are there any deadlines or action items?",
            "What documents or fees are mentioned?",
        ]
    return suggestions[:3]


def render_ask_page(ai_service: AIService) -> None:
    """Render the conversational, document-grounded Ask AI workspace."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">CONVERSATIONAL Q&amp;A</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">Ask AI</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Ask questions answered strictly from your uploaded document, with page references.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    meta = st.session_state.document_meta
    processed = st.session_state.processed_document
    if meta is None or processed is None:
        render_empty_state(
            title="No document uploaded yet",
            description=(
                "Upload an official document in 'Understand Document' first, then return here "
                "to ask questions about deadlines, eligibility, or next steps."
            ),
            action_label="Upload Document →",
            target_page="Understand Document",
        )
        return

    render_document_badge(meta)
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

    if not processed.has_text:
        st.warning("No readable text was extracted from this document, so Q&A is unavailable.")
        return

    # Suggested questions
    suggestions = _suggested_questions_for_doc()
    s_cols = st.columns(len(suggestions))
    clicked_suggestion = None
    for idx, q_text in enumerate(suggestions):
        with s_cols[idx]:
            if st.button(q_text, key=f"suggest_q_{idx}", use_container_width=True):
                clicked_suggestion = q_text

    with st.form("qa_form", clear_on_submit=True):
        question = st.text_input(
            "Ask a question about this document",
            placeholder="e.g., What is the last date to respond, and which form do I need?",
        )
        submitted = st.form_submit_button("Send Question →", type="primary")

    active_question = clicked_suggestion or (question.strip() if submitted and question.strip() else None)
    if active_question:
        target_lang = st.session_state.selected_language
        with st.spinner(f"Searching document and answering in {target_lang}..."):
            try:
                qa_result = ai_service.answer_question(
                    document_text=processed.full_text_with_pages,
                    question=active_question,
                    target_language=target_lang,
                )
                st.session_state.qa_history.append(
                    {
                        "question": active_question,
                        "answer": qa_result.answer,
                        "is_found": qa_result.is_found_in_document,
                        "pages": qa_result.page_references,
                    }
                )
            except AIServiceError as exc:
                st.error(str(exc))

    if not st.session_state.qa_history:
        render_milestone_notice(
            "Ask Anything About This Document",
            f"Click a suggested question above or type your own. Answers are grounded in '{meta.filename}' in {st.session_state.selected_language}.",
        )
    else:
        for item in reversed(st.session_state.qa_history):
            safe_q = html.escape(item["question"])
            safe_a = html.escape(item["answer"])
            pages = item.get("pages") or []
            page_str = ", ".join(f"Page {p}" for p in pages) if pages else "No page cited"
            status_label = "FOUND IN DOCUMENT" if item.get("is_found") else "NOT FOUND IN DOCUMENT"
            st.markdown(
                f"""
                <div class="as-chat-user">
                    <div class="as-card-kicker" style="margin-bottom: 0.25rem;">YOU</div>
                    <div style="color: var(--text-primary); font-weight: 500;">{safe_q}</div>
                </div>
                <div class="as-chat-ai">
                    <div class="as-card-kicker" style="margin-bottom: 0.35rem;">ANTI-SARTH · {status_label}</div>
                    <div style="color: var(--text-primary); line-height: 1.6; margin-bottom: 0.6rem;">{safe_a}</div>
                    <div style="font-family: var(--font-mono); font-size: 0.75rem; color: #38BDF8;">
                        SOURCE: {html.escape(page_str)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_my_documents_page() -> None:
    """Render documents genuinely analyzed in the current session."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">SESSION HISTORY</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">My Documents</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Documents you have uploaded and analyzed during this session.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    recent = st.session_state.recent_documents
    if not recent:
        render_empty_state(
            title="No analyzed documents in this session",
            description=(
                "Documents you upload and explain in 'Understand Document' will appear here "
                "for quick access during your session."
            ),
            action_label="Upload Document →",
            target_page="Understand Document",
        )
        return

    for idx, item in enumerate(recent):
        meta = item["meta"]
        processed = item["processed"]
        col_info, col_btn = st.columns([3.5, 1.0])
        with col_info:
            st.markdown(
                f"""
                <div class="as-card" style="margin-bottom: 0.75rem; padding: 1.1rem 1.25rem;">
                    <div class="as-card-kicker">{html.escape(item['language'].upper())} · {processed.page_count} PAGE(S)</div>
                    <div class="as-card-title" style="margin-bottom: 0.25rem;">{html.escape(meta.filename)}</div>
                    <div class="as-card-body">{html.escape(item['explanation'].overview[:160])}...</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_btn:
            st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
            if st.button("View Analysis", key=f"mydoc_open_{idx}", type="primary", use_container_width=True):
                st.session_state.document_meta = meta
                st.session_state.processed_document = processed
                st.session_state.document_explanation = item["explanation"]
                st.session_state.explanation_language = item["language"]
                st.session_state.selected_language = item["language"]
                set_page("Understand Document")
                st.rerun()


def render_settings_page() -> None:
    """Render language preferences and application information."""
    st.markdown(
        """
        <div style="margin-bottom: 1.1rem;">
            <div class="as-card-kicker">PREFERENCES</div>
            <h2 style="margin: 0.1rem 0 0.35rem 0; font-weight: 700;">Settings</h2>
            <p style="color: var(--text-secondary); margin: 0;">
                Configure your default explanation language and review application details.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<div class="as-card">', unsafe_allow_html=True)
        st.markdown('<div class="as-card-kicker">LANGUAGE PREFERENCE</div>', unsafe_allow_html=True)
        st.markdown('<div class="as-card-title">Explanation &amp; Q&amp;A Language</div>', unsafe_allow_html=True)
        selected = render_language_selector(compact=False)
        info = LANGUAGES[selected]
        st.caption(f"Active: {selected} ({info['native']}) — {info['description']}")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(
            f"""
            <div class="as-card">
                <div class="as-card-kicker">APPLICATION INFO</div>
                <div class="as-card-title">{APP_NAME}</div>
                <div class="as-card-body">
                    {APP_TAGLINE}<br/><br/>
                    <strong>Supported Formats:</strong> PDF, PNG, JPG, JPEG, TXT (up to 15 MB)<br/>
                    <strong>Languages:</strong> English, हिन्दी (Hindi), ਪੰਜਾਬੀ (Punjabi)<br/>
                    <strong>Privacy:</strong> Documents are processed in-session and never stored permanently.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
