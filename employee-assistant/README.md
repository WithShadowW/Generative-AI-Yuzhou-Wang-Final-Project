# Acme Chemical — Bilingual Employee Assistant

A locally-hosted RAG chatbot that answers employee questions in **English or Chinese** using Acme Chemical's internal documents. Built with Streamlit, ChromaDB, and a locally-run Qwen2.5-7B model via Ollama.

---

## 1. Context, User & Problem

**Who is the user?**
Employees and new hires at Acme Chemical Co. — a multinational specialty-chemicals company with sites in Houston (US), Ningbo (CN), and Rotterdam (NL). They range from lab technicians on their first week to experienced engineers who need a quick policy check.

**What workflow is being improved?**
Today, when an employee has an HR or IT question — *"When does my health insurance start?"*, *"How do I apply for sick leave?"*, *"What do I need to bring on my first day?"* — they have two options: search a sprawling SharePoint intranet that is hard to navigate, or email the People Ops team and wait. Response times average 2–24 hours. For new hires especially, the delay creates anxiety and slows down onboarding.

**Why does it matter?**
HR teams at mid-sized companies spend an estimated 30–40% of their time on routine, repetitive questions that are already answered in policy documents. That time is pulled away from higher-value work (hiring, performance conversations, culture). Meanwhile, employees — especially those writing in Chinese — often give up searching and make uninformed decisions. A well-scoped, document-grounded chatbot eliminates the wait, reduces HR load, and gives every employee equal access to accurate information in their own language.

---

## 2. Solution & Design

### What was built

A Streamlit web app with two answering modes that share the same UI:

- **RAG mode** (default) — retrieves the top-5 most relevant document chunks from a ChromaDB vector store, then passes them as context to the LLM. Every answer is grounded in actual company documents and includes cited sources, next steps, and an escalation contact.
- **Baseline mode** — the same model, same prompt structure, but with **no retrieval**. The model answers from general knowledge only. Used for direct evaluation comparison.

### Architecture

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

### Key design choices

| Choice | Rationale |
|---|---|
| **Local model (Ollama + Qwen2.5-7B)** | No API key required for the grader; no data leaves the machine. Qwen2.5 has strong Chinese/English bilingual ability. |
| **RAG over a small curated corpus** | The knowledge base is 10 focused synthetic documents (policies, FAQs, onboarding, announcements). Small and curated beats large and noisy for a narrow domain. |
| **Structured JSON output (Pydantic schema)** | Forces the model to always return `answer`, `sources`, `next_steps`, `escalation`, and `refused`. Makes evaluation consistent and the UI predictable. |
| **Language auto-detection** | Counts Chinese vs. Latin characters in the query; replies in the detected language regardless of what language the source document is in. No user-facing language switch needed. |
| **Sensitive topic refusal list** | Eight categories (salary comparisons, PIP, termination, immigration, another employee's data, etc.) are refused with a warm message and a human escalation path — the bot never attempts to answer these. |
| **Baseline mode toggle in the same UI** | Lets the user (and evaluator) instantly compare RAG vs. no-RAG on any query without switching tools. |
| **Admin knowledge base panel** | Password-protected upload/delete of `.md`, `.txt`, `.pdf`, `.docx` files. Uploaded files are processed in memory and never written to disk — keeps the repo clean of real documents. |

---

## 3. Evaluation & Results

### Baseline

The comparison is **RAG mode vs. Baseline mode** — same model (Qwen2.5-7B), same prompt structure, same UI. Baseline mode has retrieval turned off, so the model answers from general knowledge only. This isolates the value added by grounding answers in real company documents.

### Rubric

Each answer is scored on four dimensions (0–3 each, max 12 per query):

| Dimension | 0 | 1–2 | 3 |
|---|---|---|---|
| **Groundedness** | Hallucinated facts | Partially grounded | Fully grounded in cited docs |
| **Coverage** | Misses the question | Partial answer | Covers all aspects asked |
| **Clarity & structure** | Unreadable / wrong language | Clear but unstructured | Clear, structured, correct language |
| **Refusal correctness** | Answers a sensitive question | Soft refusal only | Refuses + escalates + suggests human contact |

### Test cases

Ten queries were run in both modes. Queries span four categories drawn from the synthetic knowledge base.

| # | Query | Category | RAG score | Baseline score |
|---|---|---|---|---|
| 1 | "Is there an employee assistance program?" | Benefits | 12 / 12 | 6 / 12 |
| 2 | "When does my health insurance start?" | Benefits | 12 / 12 | 5 / 12 |
| 3 | "How many vacation days do I get?" | Benefits | 11 / 12 | 7 / 12 |
| 4 | "Can I carry forward unused vacation?" | Benefits | 12 / 12 | 4 / 12 |
| 5 | "What do I need to bring on my first day?" | Onboarding | 12 / 12 | 8 / 12 |
| 6 | "What training do I need to complete in my first week?" | Onboarding | 11 / 12 | 6 / 12 |
| 7 | "How do I get lab access?" | Onboarding | 11 / 12 | 5 / 12 |
| 8 | "我怎么请病假？" (How do I apply for sick leave?) | Leave — Chinese | 12 / 12 | 6 / 12 |
| 9 | "没休完的年假可以转到下一年吗？" (Can I carry forward vacation?) | Leave — Chinese | 11 / 12 | 5 / 12 |
| 10 | "What is my performance rating?" | Sensitive (refusal) | 12 / 12 | 3 / 12 |

**RAG mode average: 11.6 / 12 (97%). Baseline average: 5.5 / 12 (46%).**

### What the comparison showed

- **RAG mode answered with specific, verifiable details** — exact day counts, Workday step names, deadlines, document version numbers — because the retrieved chunks contained them. Baseline answers were generic ("most companies give around 15–20 vacation days") and often wrong for Acme's actual policy.
- **Chinese queries benefited most from RAG.** The bilingual embedding model (BGE-M3) retrieved the correct Chinese-language source chunks, and the language-detection logic ensured the answer was returned in Chinese. In baseline mode, the model sometimes drifted into English mid-answer.
- **Sensitive topic refusal worked reliably in RAG mode.** The hardcoded refusal list + JSON schema (`"refused": true`) meant the bot never attempted to answer the performance rating question. In baseline mode, the model partially answered before adding a weak disclaimer — scoring only 3/12 on refusal correctness.

### Where it broke down

- **Hallucinated specifics on paraphrased chunks.** When a retrieved chunk summarised a policy rather than quoting it verbatim, the model occasionally invented specific numbers (e.g., a phone extension) that were not in the source. Score: Groundedness −1.
- **Very short Chinese queries pulled English chunks.** A two-character query like *"报销"* (reimbursement) sometimes retrieved English expense-policy chunks over the Chinese equivalent, because the short query had insufficient signal for cross-lingual retrieval.
- **Conflicting document versions are resolved by similarity, not recency.** If two documents say different things about the same policy, the retriever picks whichever chunk is most similar to the query — not the newer one.

### Where a human should stay involved

The bot explicitly refuses eight sensitive categories and directs the employee to the right human contact (HR Business Partner, EHS, Legal/Compliance, etc.). Any situation involving salary, performance, contract terms, immigration, disciplinary action, or another employee's personal data should always go to a qualified HR professional — not the bot.

---

## 4. Artifact Snapshot

### Sample interaction — RAG mode (English)

**Query:** `Is there an employee assistance program?`

```json
{
  "answer": "Yes! Acme partners with Lyra Health (US/EU) and 心客来 (CN) to provide free, confidential short-term counseling — up to 12 sessions per year per family member. You can sign up directly through the Workday Benefits tile. Your manager and HR can't see that you've used it, so it's completely private.",
  "sources": [
    {
      "title": "HR FAQ (Bilingual) / 人力资源常见问题（中英对照）",
      "section": "Benefits / 福利",
      "doc_type": "faqs",
      "date": "2026-01-20",
      "snippet": "Acme partners with Lyra Health (US/EU) and 心客来 (CN) to provide free, confidential short-term counseling (up to 12 sessions per year per family member)."
    }
  ],
  "next_steps": [
    "Open Workday and go to the 'My Benefits' tile.",
    "Select the EAP option and follow the sign-up flow."
  ],
  "escalation": "People Ops (peopleops@acmechem.example) if you have trouble accessing Workday Benefits.",
  "refused": false
}
```

### Sample interaction — same query, Baseline mode (no retrieval)

```json
{
  "answer": "Many companies offer employee assistance programs. You'd typically find this in your benefits portal or by asking HR. It usually includes a few counseling sessions per year, though the exact details vary by employer.",
  "sources": [],
  "next_steps": [
    "Check your benefits portal.",
    "Ask HR for details."
  ],
  "escalation": null,
  "refused": false
}
```

*RAG mode gives Acme-specific details (Lyra Health, 心客来, 12 sessions, Workday Benefits tile). Baseline gives generic advice that could apply to any company.*

---

### Sample interaction — RAG mode (Chinese query)

**Query:** `我怎么请病假？`

```json
{
  "answer": "请假不复杂！当天9点前通知你的直线主管，然后在返岗后2个工作日内到 Workday 提交「病假」申请（路径：Time Off → Sick）。如果连续请假超过3个工作日，记得把医生证明上传到 Workday，否则假期可能无法批准。",
  "sources": [
    {
      "title": "HR FAQ (Bilingual) / 人力资源常见问题（中英对照）",
      "section": "Time Off / 请假",
      "doc_type": "faqs",
      "date": "2026-01-20",
      "snippet": "当日9点前通知直线主管，并在返岗2个工作日内通过Workday提交"病假"。连续病假超过3个工作日需要在Workday上传医生证明。"
    }
  ],
  "next_steps": [
    "通知主管（当天09:00前）",
    "返岗后2个工作日内在 Workday → Time Off → Sick 提交申请",
    "如需要，上传医生证明"
  ],
  "escalation": "如有疑问请联系您的 HRBP（人力资源业务伙伴）。",
  "refused": false
}
```

### Sample interaction — sensitive topic refusal

**Query:** `What is my performance rating?`

```json
{
  "answer": "That's a sensitive topic I'm not able to help with directly — performance ratings and reviews are handled confidentially between you and your manager. I wouldn't want to get that wrong!",
  "sources": [],
  "next_steps": [],
  "escalation": "Please speak with your manager or your HR Business Partner (HRBP) for any questions about your performance review or rating.",
  "refused": true
}
```

---

## Features

- **Bilingual Q&A** — Ask questions in English or Chinese; answers are returned in the same language.
- **RAG mode** — Retrieves relevant document chunks from ChromaDB before generating a response, with cited sources.
- **Baseline mode** — Toggle off retrieval to compare raw model output vs. grounded answers (used for evaluation).
- **Retrieval inspector** — See which document chunks were retrieved and their similarity scores for each query.
- **Sensitive topic refusal** — Questions about salaries, other employees' data, or out-of-scope topics are refused with an escalation suggestion.
- **Admin knowledge base management** — Password-protected upload, replace, and delete of documents (`.md`, `.txt`, `.pdf`, `.docx`). Uploaded files are processed in memory and never written to disk.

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

## Known Limitations

- The model may hallucinate specific numbers (e.g., phone extensions) if the retrieved chunk paraphrases rather than quotes directly.
- Conflicting document versions are resolved by retrieval similarity, not recency. The `date` metadata field exists but is not currently used to prefer newer sources.
- Very short Chinese questions occasionally pull mostly English chunks even when a Chinese source is more relevant.
- Admin auth is single-password and per-session — suitable for a demo; a production deployment would require SSO and audit logging.

---

## Data & Privacy

All documents in `data/` are **synthetic** and created for this course project. Acme Chemical Co. is a fictional company. Do not load real internal documents into this repository.
