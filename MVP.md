
# AI Daily: MVP Focus, Architecture & Tech Stack

This document outlines the specific focus, activities, architectural principles, and technology stack for the Minimum Viable Product (MVP) phase of the AI Daily project, as defined in Phase 1 of the main product roadmap.

## MVP Focus

**Primary Goal:** To build and validate a functional, end-to-end pipeline for generating a curated audio digest of AI news and research **for personal use**, incorporating human review for quality assurance.

**Core Principles:**

- **Simplicity:** Avoid complexity in features and user interface. The focus is entirely on the backend workflow and the human review mechanism via file editing. No graphical user interface or user account system will be built in this phase.
    
- **Core Technology Validation:** Prove that the key technical components (data aggregation, summarization, TTS, human review input) can work together reliably.
    
- **Workflow Establishment:** Create a repeatable daily process: fetch candidates -> generate review file -> manual review & selection via file edit -> process selected -> generate audio.
    
- **Personal Utility & Quality:** The system needs to work reliably for one user (yourself) and produce a high-quality digest curated via the review process.
    

**Outcome:** A set of scripts and a defined process that, when run, fetches potential AI content, presents it for review in a file, reads the selections/additions from the edited file, processes only the selected content into a summarized audio file (MP3), stores it, and makes it accessible for listening.

## Architectural Principles (Flexibility)

Even in the MVP, the design will incorporate principles to ensure future flexibility:

1. **Modular News Aggregation:**
    
    - **Adapter Pattern:** Logic for fetching from different source types (APIs like GNews, RSS feeds, arXiv API) will be encapsulated in separate Python classes/modules ("Adapters").
        
    - **Configuration-Driven:** A configuration file will define which adapters are active and their parameters (API keys, feed URLs, search terms).
        
    - **Extensibility:** Adding/removing sources will primarily involve editing the configuration. Adding new _types_ of sources will involve creating a new adapter class adhering to a common interface.
        
2. **TTS Provider Compatibility:**
    
    - **Abstraction Layer:** The core script will interact with a generic TTS interface, not directly with a specific provider's API.
        
    - **Adapter Pattern:** Specific adapters (e.g., `ElevenLabsTTSAdapter`, `GoogleTTSAdapter`) will implement this common interface, translating the generic call into the provider-specific API request.
        
    - **Configuration-Driven:** The specific TTS provider to use will be determined by a configuration setting, allowing easy switching between supported providers.
        

## Key MVP Activities

1. **Source Identification & Candidate Fetching:**
    
    - Identify and configure a selection of high-quality AI news/research sources (prioritizing APIs and stable RSS feeds like GNews, arXiv, key blogs) via the adapter configuration.
        
    - Implement logic within the adapters to fetch data according to the configuration.
        
    - The main script orchestrates fetching a larger pool of candidate articles (e.g., 20-30) than needed for the final digest.
        
2. **Generate Review File:**
    
    - Create a script component to generate a review file (e.g., `review_candidates.md`) daily.
        
    - Format candidate articles in this file using a Markdown checklist (`- [ ] Title (Source) - [Link]`).
        
    - Include a designated section in the file for pasting additional URLs.
        
3. **Human Review & Selection (Manual File Edit):**
    
    - **Manual Step:** You review the generated `review_candidates.md` file.
        
    - You edit the file directly: change `[ ]` to `[x]` for selections and paste any additional URLs in the designated section.
        
    - You save the modified file.
        
4. **Process Selections:**
    
    - Implement logic in the main script to read the _edited_ `review_candidates.md` file.
        
    - Parse the file to identify checked items (`[x]`) and any newly pasted URLs.
        
5. **Content Summarization & TTS:**
    
    - Fetch full content if necessary only for the _selected_ items.
        
    - Integrate with a configured summarization API (e.g., OpenAI) to summarize the selected content.
        
    - Integrate with the configured TTS adapter (e.g., ElevenLabs) via the abstraction layer to convert summarized text into MP3 audio.
        
6. **Storage & Access:**
    
    - Set up simple cloud storage (e.g., AWS S3, GCS, Vercel Blob).
        
    - Upload the final generated MP3 file to storage.
        
    - Provide a simple way to access the stored audio file (e.g., direct link).
        

## News Quality Assurance & Curation Workflow

Quality is ensured through a combination of:

1. **Source Vetting:** Carefully selecting reputable sources in the initial configuration.
    
2. **Human Review:** The core quality gate is the manual review process described above, where you directly select the content for the final digest from a larger pool of candidates presented in a checklist format within a review file, with the option to add URLs directly into that file. This provides high relevance and quality control at the cost of full automation.
    

## MVP Technology Stack

- **Primary Language:** Python (Chosen for its libraries, scripting ease, AI ecosystem, and suitability for future web backend development).
    
- **Data Sources Strategy:** Prioritize APIs and RSS Feeds; design using **Adapter Pattern**.
    
    - News APIs: e.g., GNews API (utilizing the free tier)
        
    - RSS Feeds: e.g., arXiv, selected AI blogs/news sites
        
- **API Interaction:** Python `requests` library
    
- **RSS Feed Parsing:** Python `feedparser` library
    
- **Research Papers:** Python `arxiv` library
    
- **Summarization Service:** API access to a chosen LLM provider (e.g., OpenAI API, Google Gemini API).
    
- **Text-to-Speech (TTS) Service:** API access via **Adapter Pattern** to a chosen provider (e.g., ElevenLabs API, Google Cloud TTS API).
    
- **Configuration:** Simple file format (e.g., YAML, JSON) for sources, API keys (loaded via environment variables), and adapter selection.
    
- **Review File Format:** Markdown (`.md`)
    
- **Audio File Format:** MP3
    
- **Cloud Storage:** Basic object storage (e.g., AWS S3, Google Cloud Storage, Vercel Blob).
    
- **Execution Environment:** Local machine or a simple cloud VM/serverless function.
    
- **Testing Tools:** `pytest`, `pytest-mock`, `python-dotenv`.
    
- **Environment Management:** `venv`.
    

## Local Testing Strategy

Testing the backend logic locally will involve:

1. **Unit Testing:** Using `pytest` and mocking libraries (`pytest-mock`) to test individual functions (parsing, formatting, adapter logic) in isolation without external calls.
    
2. **Integration Testing:** Testing interactions between components, potentially using saved sample API/RSS data to avoid hitting live endpoints repeatedly.
    
3. **End-to-End Testing:** Running the full script locally (using API keys from `.env` file via `python-dotenv`), including the generation of the review file, simulating the manual edit, and running the processing stage to generate the final audio. Requires monitoring costs/rate limits.
    
4. **Logging:** Implementing comprehensive logging using Python's `logging` module for debugging.
    

## Future Web Transition

While the MVP is script-based for personal use, the choice of Python provides a direct path to future web application development (Phase 2+). The core logic (adapters, processing) can be integrated into Python web frameworks like **Flask** or **Django** to serve as the backend. The frontend (user interface for account management, interactive selection, playback) would likely be built separately using **JavaScript** (e.g., React, Vue) and communicate with the Python backend via APIs.

## MVP Success Metrics

- Successfully generate a coherent daily audio digest based _only_ on the content selected/added during the human review step, for 5 consecutive days.
    
- Establish a reliable and repeatable daily workflow including the manual review step via file editing.
    
- Confirm the modular adapter patterns for sources and TTS are implemented structurally, even if only one concrete adapter for each is initially used.



