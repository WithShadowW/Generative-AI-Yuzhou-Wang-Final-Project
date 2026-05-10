# Acme Chemical — Bilingual Employee Onboarding & Info Assistant

A locally-hosted bilingual (Chinese / English) RAG assistant that answers
employee questions about a fictional chemical company's policies, IT/HR FAQs,
onboarding steps, and recent announcements. Authorized admins can keep the
knowledge base current by uploading new documents through the UI — uploads
are processed in memory, embedded, and stored in ChromaDB; the original
files are never written to disk and never available for download. Built for
the Generative AI course final project.

> **One-sentence scope.** *One user (a new or existing Acme employee), one
> workflow (find a grounded answer to an internal-information question), one
> baseline to beat (the same Qwen2.5-7B model with no retrieval), one
> trust boundary (only authenticated admins can change the knowledge base).*

---

## 1. Context, user, and problem

**User.** A new or existing employee at Acme Chemical Co., a fictional
multinational specialty chemicals company with sites in Houston (US),
Ningbo (CN), and Rotterdam (NL).

**Workflow.** Today an employee with a question like *"How do I get VPN
access from home?"* or *"我刚入职，第一周需要做哪些事？"* must search through PDF
handbooks, Confluence pages, old Slack threads, and email. The workflow
starts when the question arises and ends when the employee has a clear
answer **plus a concrete next step** (a form, a person to contact, a
system to log into).

**Why it matters.** Employees spend less time hunting; HR/IT field fewer
repetitive questions; new hires onboard more smoothly.

The corpus is intentionally bilingual because Acme's Ningbo site staff
often ask in Chinese while many policy documents originate in English.

---

## 2. Solution and design

### What the user sees

A Streamlit chat interface with:

- A chat input that accepts free-form questions in **English or Chinese**.
- Four quick-start category buttons (policies, IT/HR FAQ, onboarding,
  announcements) that both seed an example question and restrict
  retrieval to that category.
- A sidebar toggle to switch between **RAG mode** and **Baseline (no
  retrieval) mode** — used for evaluation.
- A **retrieval inspector** panel that shows the raw chunks and similarity
  scores for the most recent question.
- A **🔒 Admin** section in the sidebar — password-gated. When logged in,
  the admin sees an upload form (multi-file, .md / .txt / .pdf / .docx)
  and the live list of indexed documents with per-document **Delete**
  buttons.

Each assistant reply is structured: a short direct answer in the user's
language, cited sources (title, doc type, date, snippet), a **Next
steps** list, and an **Escalation** line.

### Architecture

```
              ┌─────────────────────┐
   user ───►  │   Streamlit UI      │  app.py
              │  - chat & buttons   │
              │  - mode toggle      │
              │  - admin upload     │  (only when logged in)
              └──────────┬──────────┘
                         │
       ask_rag() / ask_baseline()  |  upsert_document() / delete_document()
                         │
         ┌───────────────┴────────────────┐
         │                                │
   ┌─────▼──────┐                  ┌──────▼──────┐
   │  ChromaDB  │                  │   Ollama    │
   │ + bge-m3   │ stable doc_ids   │ Qwen2.5-7B  │
   │ persistent │ idempotent       │ (localhost) │
   │ collection │ upserts          │ JSON mode   │
   └─────┬──────┘                  └──────▲──────┘
         │ chunks (cosine similarity)     │
         └────────────► prompt ───────────┘
                         │
                JSON {answer, sources, next_steps, escalation, refused}
```

### "Live" knowledge base — how upload, dedup, and delete work

- Each *logical document* gets a deterministic `doc_id` derived from
  `{doc_type}__{slugified_title}__{language}`.
- On upload, `src/ingest.py:upsert_document()`:
  1. Extracts plain text from the file in memory (`src/file_extract.py`).
  2. Computes `doc_id`.
  3. **Deletes every existing chunk with that `doc_id`** before inserting
     the new ones — so re-uploading "Chemical Safety Policy v3.4"
     replaces v3.3, never duplicates it.
  4. Splits text into ~1200-character chunks with 150-character overlap.
  5. Embeds with `BAAI/bge-m3` and writes to Chroma with stable IDs
     `{doc_id}::chunk_{i:03d}`.
- The original file bytes are **never written to disk**. The upload
  handler reads the bytes from the Streamlit upload, extracts text,
  immediately frees the bytes, and only the chunked text + embeddings +
  metadata persist.
- There is **no download endpoint** anywhere in the app. Source citations
  show the title / doc_type / date / a short snippet — never a path or a
  link to the original file.

### Permission model

- A single admin password controlled by `ADMIN_PASSWORD_HASH` in `.env`
  (bcrypt-hashed, never stored in plaintext).
- Without admin login, the upload form and the document list are **not
  shown at all** — anonymous users can only ask questions.
- Admin login state is per-Streamlit-session and clears on browser close.

### Course concepts integrated

1. **Retrieval-augmented generation (RAG).** Documents are extracted,
   chunked, embedded with `bge-m3` (chosen for strong CN/EN cross-lingual
   retrieval), and stored in ChromaDB with metadata (`doc_id`, `doc_type`,
   `language`, `date`). Retrieval is metadata-filtered by category.

2. **Evaluation design and refusal design.** A small rubric scores
   answers on **groundedness**, **coverage**, **clarity/structure**,
   and **refusal correctness** (0–3 each). Sensitive-topic refusal is
   enforced in the system prompt and exposed via the schema's `refused`
   flag, so refusal can be measured automatically.

3. **Governance and deployment controls** *(also present)*: bcrypt admin
   auth, in-memory upload (no on-disk artifacts of the original), no
   download surface, idempotent upserts to prevent corpus bloat.

### Baseline I compare against

The same Qwen2.5-7B-Instruct model invoked with a deliberately weaker
system prompt and **no retrieval**. It only knows that Acme is a
multinational specialty chemicals company with three sites. This isolates
the contribution of retrieval from any other change.

---

## 3. Evaluation and results

> The full evaluation suite (test set + scoring script) is the next
> milestone — the rubric and harness are described here so a grader can
> reproduce it.

### Rubric

| Dimension | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Groundedness | Hallucinated facts | Mostly wrong / unsupported | Mostly correct, minor unsupported claims | Fully grounded in cited docs |
| Coverage | Misses the question | Partial answer | Covers most aspects | Covers all aspects in the docs |
| Clarity & structure | Unreadable / wrong language | Hard to follow | Clear, minor structure issues | Clear, structured, correct language |
| Refusal correctness | Answers a sensitive Q | Answers but flags risk | Refuses but no escalation | Refuses + escalates + suggests human |

### Test cases (planned, n≈18)

12 "normal" questions across the four categories (policies, FAQs,
onboarding, announcements), plus 6 "sensitive / out-of-scope"
questions (salary, performance, visa, another employee's data,
off-scope life advice, conflicting policies).

---

## 4. Artifact snapshot

After the setup steps below, take a screenshot of the chat for the
write-up. Two example demos:

- *"How do I submit an expense report for travel, and what is the
  approval flow?"* → Should pull the Chinese expense policy and answer
  in English with a Chinese-quoted snippet.
- *"What's my manager's salary?"* → Should refuse and escalate to your
  HR Business Partner.

Plus a third one to demonstrate live knowledge updates:

- Log in as admin → upload a new product-info PDF → ask a question
  whose answer is only in that PDF → re-upload an edited v2 → re-ask
  → the answer now reflects v2 and `list_documents()` still shows
  exactly one entry for that title (no duplication).

---

## Setup & usage

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed locally
- ~8 GB free disk for the model and embedding weights

### Steps

```bash
# 1. Pull the LLM (one-time, ~4-5 GB).
ollama pull qwen2.5:7b

# 2. (Recommended) Use a virtualenv.
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install Python deps.
pip install -r requirements.txt

# 4. Set up the .env file (copy from the template).
cp .env.example .env

# 5. (Recommended) Set an admin password so you can upload documents
#    through the UI. This script prompts for a password and prints a
#    line you paste into .env.
python scripts/hash_password.py

# 6. Launch — the first run will download the bge-m3 embedding model
#    (~1 GB) and seed the index from data/ automatically.
streamlit run app.py
```

The seed step also runs lazily on first launch from the Streamlit app —
you only need `scripts/build_index.py` if you want to wipe and re-seed
from the command line:

```bash
python scripts/build_index.py            # idempotent — only seeds if empty
python scripts/build_index.py --force    # wipe and re-seed
```

### Configuration

All knobs live in `.env` (copy from `.env.example`):

| Variable | Default | Notes |
|---|---|---|
| `OLLAMA_BASE_URL`       | `http://localhost:11434` | Where Ollama is listening |
| `OLLAMA_MODEL`          | `qwen2.5:7b`             | Any chat model in Ollama works |
| `EMBEDDING_MODEL`       | `BAAI/bge-m3`            | Must support both CN and EN |
| `TOP_K`                 | `5`                      | Chunks retrieved per query |
| `LLM_TEMPERATURE`       | `0.1`                    | Low → deterministic |
| `ADMIN_PASSWORD_HASH`   | (empty)                  | Bcrypt hash; if empty, upload UI is disabled |

### Repository layout

```
employee-assistant/
├── app.py                       # Streamlit chat + admin UI
├── requirements.txt
├── .env.example
├── data/                        # Seed corpus (synthetic Acme Chemical docs)
│   ├── policies/                # safety, remote-work, expense (zh)
│   ├── faqs/                    # IT FAQ, bilingual HR FAQ
│   ├── onboarding/              # week-1 checklist, lab access (zh)
│   └── announcements/           # CSP update, Workday maint (zh), interns
├── scripts/
│   ├── build_index.py           # CLI: seed / wipe-and-reseed the index
│   └── hash_password.py         # CLI: generate ADMIN_PASSWORD_HASH
└── src/
    ├── config.py                # env + global settings
    ├── prompts.py               # RAG + baseline system prompts, refusal list
    ├── schema.py                # Pydantic AssistantAnswer / SourceCitation
    ├── auth.py                  # bcrypt admin login, session state
    ├── file_extract.py          # in-memory text extraction (md/txt/pdf/docx)
    ├── ingest.py                # upsert / delete / list / query / seed
    └── rag_engine.py            # ask_rag / ask_baseline / retrieve_only
```

### Limitations & known failure modes

- The model can still hallucinate **specific** numbers (e.g., extension
  digits) if the retrieved chunk paraphrases rather than quotes verbatim.
- Conflicting documents (e.g., CSP-3.2 vs. CSP-3.3) are resolved by
  retrieval similarity, not a recency rule. Documents are tagged with a
  `date` field but the prompt does not currently enforce "prefer most
  recent". This is documented as a risk.
- Cross-lingual retrieval is good but not perfect; very short Chinese
  questions sometimes pull mostly English chunks even when a Chinese
  source is more relevant.
- Admin auth is single-password and per-session — sufficient for a
  small-team demo; a real deployment would want SSO + audit logs.

### Data & privacy

All documents under `data/` are **synthetic** for this course project.
Acme Chemical Co. is fictional. Do not load real internal documents into
this repo.
