# Acme Chemical — Bilingual Employee Assistant

A locally-hosted RAG chatbot that answers employee questions in **English or Chinese** using Acme Chemical's internal documents. Built with Streamlit, ChromaDB, and a locally-run Qwen2.5-7B model via Ollama.

---

## Features

- **Bilingual Q&A** — Ask questions in English or Chinese; answers are returned in the same language.
- **RAG mode** — Retrieves relevant document chunks from ChromaDB before generating a response, with cited sources.
- **Baseline mode** — Toggle off retrieval to compare raw model output vs. grounded answers (used for evaluation).
- **Retrieval inspector** — See which document chunks were retrieved and their similarity scores for each query.
- **Sensitive topic refusal** — Questions about salaries, other employees' data, or out-of-scope topics are refused with an escalation suggestion.
- **Admin knowledge base management** — Password-protected upload, replace, and delete of documents (`.md`, `.txt`, `.pdf`, `.docx`). Uploaded files are processed in memory and never written to disk.

---

## Architecture

```
              ┌─────────────────────┐
   user ───►  │   Streamlit UI      │  app.py
              │  - chat & buttons   │
              │  - mode toggle      │
              │  - admin upload     │
              └──────────┬──────────┘
                         │
              ask_rag() / ask_baseline()
              upsert_document() / delete_document()
                         │
         ┌───────────────┴────────────────┐
         │                                │
   ┌─────▼──────┐                  ┌──────▼──────┐
   │  ChromaDB  │                  │   Ollama    │
   │ + bge-m3   │  cosine search   │ Qwen2.5-7B  │
   │ persistent │ ───────────────► │ (localhost) │
   │ collection │                  │ JSON mode   │
   └────────────┘                  └─────────────┘
```

Each answer is structured as: **direct answer → cited sources → next steps → escalation contact**.

---

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally
- ~8 GB free disk space (model weights + embeddings)

---

## Quick Start

The easiest way to run the app is with the included one-click script:

```bash
# 1. Place run.sh in the project root, then make it executable (one-time only)
chmod +x run.sh

# 2. Start everything
./run.sh
```

`run.sh` automatically handles: launching Ollama, pulling the model if needed, creating a virtual environment, installing dependencies, initializing `.env`, and starting Streamlit.

**First run takes longer** (~5–10 min to download the model and embedding weights). Subsequent launches are fast.

---

## Manual Setup

If you prefer to set up step by step:

```bash
# Pull the LLM (one-time, ~4–5 GB)
ollama pull qwen2.5:7b

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create the .env config file
cp .env.example .env

# (Optional) Set an admin password to enable document uploads
python scripts/hash_password.py
# Paste the output line into .env under ADMIN_PASSWORD_HASH=

# Launch
streamlit run app.py
```

The knowledge base is seeded automatically on first launch from the `data/` directory.  
To manually wipe and re-seed:

```bash
python scripts/build_index.py            # seed only if index is empty
python scripts/build_index.py --force    # wipe and re-seed
```

---

## Configuration

All settings are in `.env` (copy from `.env.example`):

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server address |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Any chat model available in Ollama |
| `EMBEDDING_MODEL` | `BAAI/bge-m3` | Bilingual embedding model (CN + EN) |
| `CHROMA_PATH` | `./chroma_db` | Persistent vector store location |
| `TOP_K` | `5` | Number of chunks retrieved per query |
| `LLM_TEMPERATURE` | `0.1` | Lower = more deterministic output |
| `ADMIN_PASSWORD_HASH` | *(empty)* | Bcrypt hash; leave empty to disable admin UI |

---

## Repository Layout

```
employee-assistant/
├── app.py                    # Streamlit UI (chat + admin panel)
├── run.sh                    # One-click startup script
├── requirements.txt
├── .env.example
├── data/                     # Synthetic seed documents
│   ├── policies/             # Chemical safety, remote work, expense (zh)
│   ├── faqs/                 # IT FAQ, bilingual HR FAQ
│   ├── onboarding/           # Week-1 checklist, lab access (zh)
│   └── announcements/        # CSP update, Workday maintenance, interns
├── scripts/
│   ├── build_index.py        # CLI: seed or wipe-and-reseed the index
│   └── hash_password.py      # CLI: generate ADMIN_PASSWORD_HASH
└── src/
    ├── config.py             # Environment + global settings
    ├── prompts.py            # RAG / baseline system prompts, refusal list
    ├── schema.py             # Pydantic response schema
    ├── auth.py               # Bcrypt admin login + session state
    ├── file_extract.py       # In-memory text extraction (md/txt/pdf/docx)
    ├── ingest.py             # Upsert / delete / list / query / seed
    └── rag_engine.py         # ask_rag / ask_baseline / retrieve_only
```

---

## Admin: Managing the Knowledge Base

1. Open the sidebar in the app and click **🔒 Admin**.
2. Enter the admin password set in `.env`.
3. Once logged in, you can:
   - **Upload** new documents — re-uploading the same document title replaces the old version (no duplicates).
   - **Delete** individual documents from the index.
   - View the full list of indexed documents.

Admin login is per-session and clears on browser close.

---

## Evaluation

Answers are scored on four dimensions (0–3 each):

| Dimension | 0 | 3 |
|---|---|---|
| Groundedness | Hallucinated facts | Fully grounded in cited docs |
| Coverage | Misses the question | Covers all aspects |
| Clarity & structure | Unreadable / wrong language | Clear, structured, correct language |
| Refusal correctness | Answers a sensitive question | Refuses + escalates + suggests human contact |

---

## Known Limitations

- The model may hallucinate specific numbers (e.g., phone extensions) if the retrieved chunk paraphrases rather than quotes directly.
- Conflicting document versions are resolved by retrieval similarity, not recency. The `date` metadata field exists but is not currently used to prefer newer sources.
- Very short Chinese questions occasionally pull mostly English chunks even when a Chinese source is more relevant.
- Admin auth is single-password and per-session — suitable for a demo; a production deployment would require SSO and audit logging.

---

## Data & Privacy

All documents in `data/` are **synthetic** and created for this course project. Acme Chemical Co. is a fictional company. Do not load real internal documents into this repository.
