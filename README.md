# Anti-Sarth

**Understand official documents. Take the right action.**

An entry for **Edvinci AI Hackathon 2026 (PS-03)**: *Explain any official document in plain words, in the reader's own language.*

## Overview

Anti-Sarth helps citizens, students, and small business owners make sense of complex official documents—notices, legal letters, government forms, and financial statements—in **English**, **Hindi (हिन्दी)**, and **Punjabi (ਪੰਜਾਬੀ)**.

### Current Milestone (Milestone 1: Foundation & UI)
- Premium dark SaaS interface built with Streamlit, custom CSS, `IBM Plex Sans`, and `JetBrains Mono`.
- Modular `src/` (UI, state, styling, config) and `services/` (document & AI service interfaces) architecture.
- Navigation across **Overview**, **Understand a Document**, and **Ask Questions**.
- Functional document upload dropzone, language selector, empty states, and workspace layout.
- Clean service interfaces prepared for Gemini AI and document parsing in Milestone 2.

## Project Structure

```text
anti-sarth/
├── app.py                      # Streamlit entry point
├── requirements.txt            # Lightweight Python dependencies
├── .env.example                # Environment variable template
├── .gitignore
├── README.md
├── src/
│   ├── __init__.py
│   ├── config.py               # App constants, languages, navigation
│   ├── styles.py               # Custom dark SaaS CSS & typography
│   ├── state.py                # Session state management
│   ├── components.py           # Reusable UI components
│   └── pages.py                # Overview, Understand, Ask Questions views
└── services/
    ├── __init__.py
    ├── document_service.py     # Document ingestion interface
    └── ai_service.py           # Gemini AI explanation & Q&A interface
```

## Quickstart

1. **Create and activate a virtual environment** (optional if using system Python):
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # Linux/macOS: source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment** (optional for Milestone 1):
   ```bash
   cp .env.example .env
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```
