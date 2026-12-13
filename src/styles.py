"""Custom CSS and visual design system for Anti-Sarth."""

import streamlit as st


def inject_custom_css() -> None:
    """Inject midnight navy SaaS theme, typography, and responsive styles."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            --bg-primary: #060913;
            --bg-secondary: #0B1020;
            --surface-card: rgba(15, 23, 42, 0.72);
            --surface-elevated: rgba(22, 32, 58, 0.85);
            --border-subtle: rgba(148, 163, 184, 0.14);
            --border-accent: rgba(99, 102, 241, 0.42);
            --text-primary: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
            --accent-blue: #38BDF8;
            --accent-indigo: #6366F1;
            --accent-violet: #8B5CF6;
            --font-sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-mono: 'JetBrains Mono', monospace;
        }

        /* Global App Canvas */
        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(99, 102, 241, 0.16), transparent 36%),
                radial-gradient(circle at 88% 14%, rgba(139, 92, 246, 0.14), transparent 34%),
                radial-gradient(circle at 50% 90%, rgba(56, 189, 248, 0.08), transparent 42%),
                var(--bg-primary);
            color: var(--text-primary);
            font-family: var(--font-sans);
        }

        /* Hide default Streamlit chrome */
        #MainMenu, footer, header[data-testid="stHeader"] {
            visibility: hidden;
            height: 0;
        }

        .block-container {
            max-width: 1180px;
            padding-top: 1.75rem;
            padding-bottom: 3.5rem;
            padding-left: 2rem;
            padding-right: 2rem;
        }

        h1, h2, h3, h4, p, li, label, span, div {
            font-family: var(--font-sans);
        }

        /* Brand & Pill Badges */
        .as-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            background: rgba(99, 102, 241, 0.12);
            border: 1px solid rgba(99, 102, 241, 0.32);
            color: #C7D2FE;
            font-family: var(--font-mono);
            font-size: 0.74rem;
            font-weight: 500;
            letter-spacing: 0.03em;
        }

        .as-badge-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #38BDF8;
            box-shadow: 0 0 10px #38BDF8;
        }

        /* Top Navigation Bar */
        .as-brand-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 1rem;
            padding-bottom: 1.15rem;
            margin-bottom: 1.25rem;
            border-bottom: 1px solid var(--border-subtle);
        }

        .as-logo {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .as-logo-mark {
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, #4F46E5 0%, #8B5CF6 60%, #38BDF8 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: var(--font-mono);
            font-weight: 600;
            font-size: 0.95rem;
            color: #FFFFFF;
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.35);
        }

        .as-logo-title {
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--text-primary);
            line-height: 1.15;
        }

        .as-logo-sub {
            font-size: 0.8rem;
            color: var(--text-secondary);
        }

        /* Hero Section */
        .as-hero {
            padding: 2.5rem 2.25rem;
            border-radius: 20px;
            background: linear-gradient(145deg, rgba(15, 23, 42, 0.88), rgba(11, 16, 32, 0.92));
            border: 1px solid var(--border-subtle);
            box-shadow: 0 24px 60px rgba(2, 6, 23, 0.6);
            margin-bottom: 1.75rem;
        }

        .as-hero-title {
            font-size: clamp(2rem, 3.6vw, 3.1rem);
            font-weight: 700;
            line-height: 1.12;
            letter-spacing: -0.03em;
            margin: 1rem 0 0.9rem 0;
            color: var(--text-primary);
        }

        .as-gradient-text {
            background: linear-gradient(90deg, #E0E7FF 0%, #818CF8 48%, #38BDF8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .as-hero-desc {
            font-size: 1.06rem;
            line-height: 1.65;
            color: var(--text-secondary);
            max-width: 720px;
            margin-bottom: 0;
        }

        /* Glass Cards */
        .as-card {
            background: var(--surface-card);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1.4rem 1.5rem;
            height: 100%;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }

        .as-card:hover {
            border-color: var(--border-accent);
        }

        .as-card-kicker {
            font-family: var(--font-mono);
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent-blue);
            margin-bottom: 0.55rem;
        }

        .as-card-title {
            font-size: 1.08rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 0.45rem;
        }

        .as-card-body {
            font-size: 0.92rem;
            line-height: 1.55;
            color: var(--text-secondary);
        }

        /* Empty State & Milestone Notice */
        .as-empty-state {
            border: 1px dashed rgba(148, 163, 184, 0.28);
            border-radius: 16px;
            padding: 2.25rem 1.5rem;
            text-align: center;
            background: rgba(15, 23, 42, 0.45);
        }

        .as-empty-icon {
            font-family: var(--font-mono);
            font-size: 1.35rem;
            color: var(--accent-indigo);
            margin-bottom: 0.6rem;
        }

        .as-milestone-banner {
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
            background: linear-gradient(135deg, rgba(79, 70, 229, 0.14), rgba(56, 189, 248, 0.08));
            border: 1px solid rgba(99, 102, 241, 0.35);
            margin-top: 0.75rem;
        }

        .as-milestone-title {
            font-size: 0.96rem;
            font-weight: 600;
            color: #E0E7FF;
            margin-bottom: 0.3rem;
        }

        .as-milestone-text {
            font-size: 0.89rem;
            line-height: 1.55;
            color: #CBD5E1;
        }

        .as-mono-meta {
            font-family: var(--font-mono);
            font-size: 0.8rem;
            color: #A5B4FC;
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.75rem 1rem;
        }

        /* Streamlit Widget Overrides */
        div.stButton > button {
            border-radius: 10px;
            border: 1px solid var(--border-subtle);
            background: rgba(15, 23, 42, 0.85);
            color: var(--text-primary);
            font-weight: 500;
            padding: 0.5rem 1rem;
            transition: all 0.18s ease;
        }

        div.stButton > button:hover {
            border-color: var(--accent-indigo);
            background: rgba(99, 102, 241, 0.18);
            color: #FFFFFF;
        }

        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #4F46E5 0%, #6366F1 55%, #7C3AED 100%);
            border: 1px solid rgba(165, 180, 252, 0.35);
            color: #FFFFFF;
            box-shadow: 0 8px 22px rgba(79, 70, 229, 0.35);
        }

        div.stButton > button[kind="primary"]:hover {
            box-shadow: 0 10px 26px rgba(99, 102, 241, 0.5);
            transform: translateY(-1px);
        }

        /* File Uploader */
        section[data-testid="stFileUploaderDropzone"] {
            background: rgba(15, 23, 42, 0.65);
            border: 1.5px dashed rgba(99, 102, 241, 0.45);
            border-radius: 16px;
            padding: 1.5rem;
        }

        section[data-testid="stFileUploaderDropzone"]:hover {
            border-color: var(--accent-blue);
            background: rgba(22, 32, 58, 0.75);
        }

        /* Selectbox & Text Input */
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            background-color: rgba(15, 23, 42, 0.85) !important;
            border-color: var(--border-subtle) !important;
            border-radius: 10px !important;
            color: var(--text-primary) !important;
        }

        /* Numbered Checklist (Your Next Steps) */
        .as-step-item {
            display: flex;
            align-items: flex-start;
            gap: 0.75rem;
            padding: 0.65rem 0.75rem;
            border-radius: 10px;
            background: rgba(15, 23, 42, 0.55);
            border: 1px solid var(--border-subtle);
            margin-bottom: 0.55rem;
        }

        .as-step-num {
            flex-shrink: 0;
            width: 24px;
            height: 24px;
            border-radius: 7px;
            background: rgba(99, 102, 241, 0.2);
            border: 1px solid rgba(99, 102, 241, 0.45);
            color: #C7D2FE;
            font-family: var(--font-mono);
            font-size: 0.75rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        /* Conversational Chat Bubbles */
        .as-chat-user {
            background: rgba(99, 102, 241, 0.14);
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 14px 14px 4px 14px;
            padding: 0.9rem 1.15rem;
            margin-bottom: 0.55rem;
        }

        .as-chat-ai {
            background: var(--surface-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px 14px 14px 4px;
            padding: 1rem 1.2rem;
            margin-bottom: 1.1rem;
        }

        .as-doc-preview {
            font-family: var(--font-mono);
            font-size: 0.78rem;
            line-height: 1.55;
            color: #94A3B8;
            background: rgba(6, 9, 19, 0.75);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.85rem 1rem;
            max-height: 220px;
            overflow-y: auto;
            white-space: pre-wrap;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
                padding-top: 1rem;
            }
            .as-hero {
                padding: 1.5rem 1.25rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
