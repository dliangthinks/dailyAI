# Project Brief: AI Daily MVP

**Goal:** Build and validate a functional, end-to-end pipeline for generating a curated audio digest of AI news and research **for personal use**.

**Core Functionality:**
1.  Fetch candidate articles/papers from configured sources (APIs, RSS).
2.  Generate a Markdown file (`review_candidates.md`) with candidates presented as a checklist.
3.  Allow manual review and selection by editing the Markdown file (checking boxes, adding URLs).
4.  Process the edited file to identify selected/added content.
5.  Summarize selected content using an LLM API.
6.  Convert summaries to audio (MP3) using a TTS API.
7.  Upload the final MP3 to cloud storage.

**Key Principles:**
*   **Simplicity:** Focus on backend workflow and file-based human review. No GUI.
*   **Validation:** Prove core tech components work together.
*   **Workflow:** Establish a repeatable daily process.
*   **Modularity:** Use Adapter pattern for data sources and TTS.
*   **Configuration:** Drive sources, API keys, and adapters via config files/env vars.

**Target User (MVP):** Personal use (the developer).

**Technology:** Python-based scripts, Markdown for review, MP3 audio output, cloud storage. 