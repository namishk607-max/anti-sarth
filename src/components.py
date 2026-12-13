"""Reusable UI components for Anti-Sarth."""

import html
from typing import List, Optional
import streamlit as st

from services.ai_service import DocumentExplanation, SourcedFact
from services.document_service import DocumentMetadata
from src.config import APP_NAME, APP_TAGLINE, HACKATHON_BADGE, LANGUAGES, NAV_PAGES
from src.state import set_page


def render_top_nav() -> None:
    """Render the brand header, navigation tabs, and language selector."""
    st.markdown(
        f"""
        <div class="as-brand-row">
            <div class="as-logo">
                <div class="as-logo-mark">AS</div>
                <div>
                    <div class="as-logo-title">{APP_NAME}</div>
                    <div class="as-logo-sub">{APP_TAGLINE}</div>
                </div>
            </div>
            <div class="as-badge">
                <span class="as-badge-dot"></span>
                <span>{HACKATHON_BADGE}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav_cols = st.columns([0.85, 1.35, 0.85, 1.15, 0.85, 1.25])
    for idx, page in enumerate(NAV_PAGES):
        with nav_cols[idx]:
            is_active = st.session_state.active_page == page
            if st.button(
                page,
                key=f"nav_{page}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                set_page(page)
                st.rerun()

    with nav_cols[5]:
        render_language_selector(compact=True)

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)


def render_language_selector(compact: bool = False) -> str:
    """Render the English / Hindi / Punjabi language selector."""
    options = list(LANGUAGES.keys())
    current = st.session_state.selected_language
    index = options.index(current) if current in options else 0

    label = "Output Language" if not compact else "Language"
    widget_key = "language_selector_nav" if compact else "language_selector_workspace"
    selected = st.selectbox(
        label,
        options=options,
        index=index,
        format_func=lambda lang: f"{lang} · {LANGUAGES[lang]['native']}",
        label_visibility="collapsed" if compact else "visible",
        key=widget_key,
    )
    st.session_state.selected_language = selected
    return selected


def render_empty_state(title: str, description: str, action_label: str, target_page: str) -> None:
    """Render a clean empty state card with a primary call-to-action."""
    safe_title = html.escape(title)
    safe_desc = html.escape(description)
    st.markdown(
        f"""
        <div class="as-empty-state">
            <div class="as-empty-icon">[ NO DOCUMENT STAGED ]</div>
            <div class="as-card-title">{safe_title}</div>
            <div class="as-card-body" style="max-width: 520px; margin: 0.4rem auto 0 auto;">
                {safe_desc}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height: 0.85rem;'></div>", unsafe_allow_html=True)
    col_l, col_c, col_r = st.columns([1.4, 1.2, 1.4])
    with col_c:
        if st.button(action_label, type="primary", use_container_width=True):
            set_page(target_page)
            st.rerun()


def render_milestone_notice(title: str, message: str) -> None:
    """Render an honest placeholder banner for upcoming Milestone 2 AI features."""
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    st.markdown(
        f"""
        <div class="as-milestone-banner">
            <div class="as-milestone-title">✦ {safe_title}</div>
            <div class="as-milestone-text">{safe_msg}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_document_badge(meta: DocumentMetadata) -> None:
    """Render a compact monospace metadata card for the currently staged document."""
    safe_name = html.escape(meta.filename)
    safe_type = html.escape(meta.file_type)
    safe_size = html.escape(meta.size_display)
    safe_status = html.escape(meta.status)
    st.markdown(
        f"""
        <div class="as-mono-meta">
            <div><strong>FILE:</strong> {safe_name}</div>
            <div><strong>TYPE:</strong> {safe_type} &nbsp;|&nbsp; <strong>SIZE:</strong> {safe_size}</div>
            <div><strong>STATUS:</strong> {safe_status}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _page_badge_html(page_ref: Optional[int]) -> str:
    if page_ref is None:
        return ""
    return (
        f'<span style="font-family: var(--font-mono); font-size: 0.72rem; '
        f'color: #38BDF8; background: rgba(56, 189, 248, 0.12); '
        f'border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 6px; '
        f'padding: 0.1rem 0.45rem; margin-left: 0.45rem;">Page {page_ref}</span>'
    )


def _render_fact_card(title: str, kicker: str, items: List[SourcedFact]) -> None:
    if not items:
        return
    rows = "".join(
        f"<li style='margin-bottom: 0.45rem; color: var(--text-secondary);'>"
        f"{html.escape(item.detail)}{_page_badge_html(item.page_ref)}</li>"
        for item in items
    )
    st.markdown(
        f"""
        <div class="as-card" style="margin-bottom: 0.9rem;">
            <div class="as-card-kicker">{html.escape(kicker)}</div>
            <div class="as-card-title">{html.escape(title)}</div>
            <ul style="margin: 0.5rem 0 0 1.1rem; padding: 0;">{rows}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_explanation_cards(explanation: DocumentExplanation, target_language: str) -> None:
    """Render structured AI explanation cards with source page references."""
    st.markdown(
        f"""
        <div class="as-card" style="margin-bottom: 1rem;">
            <div class="as-card-kicker">PLAIN-LANGUAGE OVERVIEW · {html.escape(target_language.upper())}</div>
            <div class="as-card-title">What This Document Means</div>
            <div class="as-card-body" style="color: var(--text-primary);">{html.escape(explanation.overview)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Prominent Important Dates & Action Items
    col_dates, col_actions = st.columns(2, gap="medium")
    with col_dates:
        if explanation.important_dates:
            rows = "".join(
                f"<li style='margin-bottom: 0.5rem; color: var(--text-secondary);'>"
                f"<strong style='color: var(--text-primary);'>{html.escape(d.label)}:</strong> "
                f"{html.escape(d.date)}{_page_badge_html(d.page_ref)}</li>"
                for d in explanation.important_dates
            )
            st.markdown(
                f"""
                <div class="as-card" style="border-color: rgba(56, 189, 248, 0.38); margin-bottom: 0.9rem;">
                    <div class="as-card-kicker">DEADLINES &amp; TIMELINE</div>
                    <div class="as-card-title">Important Dates</div>
                    <ul style="margin: 0.5rem 0 0 1.1rem; padding: 0;">{rows}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_actions:
        if explanation.action_items:
            steps_html = "".join(
                f"<div class='as-step-item'>"
                f"<div class='as-step-num'>{idx + 1}</div>"
                f"<div style='color: var(--text-secondary); font-size: 0.92rem; line-height: 1.5;'>"
                f"{html.escape(a.action)}{_page_badge_html(a.page_ref)}</div>"
                f"</div>"
                for idx, a in enumerate(explanation.action_items)
            )
            st.markdown(
                f"""
                <div class="as-card" style="border-color: rgba(99, 102, 241, 0.45); margin-bottom: 0.9rem;">
                    <div class="as-card-kicker">YOUR NEXT STEPS</div>
                    <div class="as-card-title" style="margin-bottom: 0.7rem;">Action Checklist</div>
                    {steps_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Secondary structured sections
    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        _render_fact_card("Eligibility", "WHO THIS APPLIES TO", explanation.eligibility)
        _render_fact_card("Required Documents", "WHAT TO PREPARE", explanation.required_documents)
        _render_fact_card("Fees & Payments", "COSTS MENTIONED", explanation.fees)
    with col_b:
        _render_fact_card("Obligations & Rules", "REQUIREMENTS", explanation.obligations)
        _render_fact_card("Warnings & Penalties", "WATCH OUT FOR", explanation.warnings)

    if explanation.not_found_in_document:
        missing_items = "".join(
            f"<li style='margin-bottom: 0.35rem;'>{html.escape(item)}</li>"
            for item in explanation.not_found_in_document
        )
        st.markdown(
            f"""
            <div class="as-mono-meta" style="margin-top: 0.4rem;">
                <strong>NOT STATED IN THIS DOCUMENT:</strong>
                <ul style="margin: 0.4rem 0 0 1.1rem; padding: 0;">{missing_items}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
