"""Streamlit chat UI for the Acme Chemical Co. internal assistant.

Run with:
    streamlit run app.py

Prereqs:
    1. `ollama serve` is running locally and `ollama pull qwen2.5:7b` succeeded.
    2. (Optional, recommended) An admin password hash in .env so you can
       upload/delete documents through the UI:
           python scripts/hash_password.py
       then paste the printed line into .env.
"""
from __future__ import annotations

import time
import traceback

import streamlit as st

from src import auth, ingest
from src.config import CATEGORY_LABELS, DOC_TYPES, LANGUAGE_CHOICES, SETTINGS
from src.file_extract import SUPPORTED_EXTENSIONS, extract_text
from src.rag_engine import ask_baseline, ask_rag, retrieve_only
from src.schema import AssistantAnswer

st.set_page_config(
    page_title="Acme Chemical — Employee Assistant",
    page_icon="🧪",
    layout="wide",
)


# ---------------------------------------------------------------------
# One-time seed: if the Chroma collection is empty, ingest the bundled
# markdown corpus under data/ so the app is useful out-of-the-box.
# ---------------------------------------------------------------------
@st.cache_resource(show_spinner="First launch — building the document index…")
def _ensure_seeded():
    return ingest.ensure_seeded()


_did_seed = _ensure_seeded()


# =====================================================================
# SIDEBAR
# =====================================================================
with st.sidebar:
    st.title("🧪 Acme Assistant")
    st.caption(
        "Bilingual (中/EN) RAG assistant over Acme's internal policies, "
        "FAQs, onboarding docs, and announcements."
    )

    # --------- Mode + category filter ---------
    st.divider()
    st.subheader("Answer mode")
    mode = st.radio(
        "Answer source",
        options=["RAG (with retrieval)", "Baseline (no retrieval)"],
        index=0,
        label_visibility="collapsed",
        help=(
            "Switch to *Baseline* to compare the same model with no access "
            "to the document index — this is the simpler comparison the "
            "evaluation rubric scores against."
        ),
    )

    st.subheader("Category filter")
    category_choice = st.radio(
        "Restrict retrieval to:",
        options=["(any)"] + list(CATEGORY_LABELS.keys()),
        index=0,
        label_visibility="collapsed",
        format_func=lambda k: "(any)"
        if k == "(any)"
        else f"{k} — {CATEGORY_LABELS[k][1]}",
    )
    selected_category = None if category_choice == "(any)" else category_choice

    show_inspector = st.checkbox(
        "Show retrieval inspector",
        value=False,
        help="Show the raw retrieved chunks (no LLM call) for the most recent question.",
    )

    # --------- Admin section ---------
    st.divider()
    st.subheader("🔒 Admin")

    if not auth.is_configured():
        st.caption(
            "Admin upload is disabled — no `ADMIN_PASSWORD_HASH` set in `.env`. "
            "Run `python scripts/hash_password.py` and add the printed line."
        )
    elif not auth.is_admin():
        with st.form("login_form", clear_on_submit=True):
            pw = st.text_input("Admin password", type="password")
            if st.form_submit_button("Log in", use_container_width=True):
                if auth.login(pw):
                    st.success("Logged in.")
                    st.rerun()
                else:
                    st.error("Wrong password.")
    else:
        st.success("Logged in as admin.")
        if st.button("Log out", use_container_width=True):
            auth.logout()
            st.rerun()

    # --------- Status footer ---------
    st.divider()
    try:
        n_chunks = ingest.collection_count()
    except Exception:  # noqa: BLE001
        n_chunks = -1
    st.caption(
        f"**Index status:** {n_chunks} chunks in `{SETTINGS.chroma_collection}`"
        + ("  · seeded on first launch" if _did_seed else "")
    )
    st.code(
        f"LLM:   {SETTINGS.ollama_model} @ {SETTINGS.ollama_base_url}\n"
        f"Embed: {SETTINGS.embedding_model}\n"
        f"top_k: {SETTINGS.top_k}",
        language="text",
    )
    st.caption(
        "Draft assistant — **never use for salary, performance, contract, "
        "visa, legal, or compliance decisions**."
    )


# =====================================================================
# ADMIN PANEL (separate from the chat — only visible when logged in)
# =====================================================================
if auth.is_admin():
    with st.expander("📥 Admin: upload & manage documents", expanded=True):
        st.markdown(
            "Uploads are processed entirely in memory: the raw file is "
            "**never written to disk**. Only the extracted text is chunked, "
            "embedded with `bge-m3`, and stored in ChromaDB. Re-uploading "
            "a document with the same **title + type + language** REPLACES "
            "the old version (no duplicates accumulate)."
        )

        with st.form("upload_form", clear_on_submit=True):
            uploaded_files = st.file_uploader(
                "Choose one or more files",
                type=SUPPORTED_EXTENSIONS,
                accept_multiple_files=True,
                help="Supported: " + ", ".join(SUPPORTED_EXTENSIONS),
            )
            col_a, col_b, col_c, col_d = st.columns([2, 1, 1, 1])
            with col_a:
                title_override = st.text_input(
                    "Title override (optional)",
                    help=(
                        "Used as the document's logical name. Leave blank "
                        "to use the file's name (or the markdown front-matter "
                        "title, if present)."
                    ),
                )
            with col_b:
                doc_type = st.selectbox("Doc type", DOC_TYPES, index=0)
            with col_c:
                language = st.selectbox("Language", LANGUAGE_CHOICES, index=0)
            with col_d:
                doc_date = st.text_input(
                    "Date (YYYY-MM-DD)",
                    placeholder="optional",
                    max_chars=10,
                )

            submitted = st.form_submit_button(
                "Process & upsert",
                use_container_width=True,
                type="primary",
            )

            if submitted:
                if not uploaded_files:
                    st.warning("No files selected.")
                else:
                    for f in uploaded_files:
                        try:
                            data = f.read()
                            text, parsed_meta = extract_text(f.name, data)
                            # Free the bytes immediately — they were never on disk,
                            # and we don't keep them in memory either.
                            del data
                            chosen_title = (
                                title_override.strip()
                                or parsed_meta.get("title")
                                or f.name.rsplit(".", 1)[0]
                            )
                            chosen_lang = parsed_meta.get("language") or language
                            chosen_date = doc_date.strip() or parsed_meta.get("date", "")
                            chosen_type = parsed_meta.get("doc_type") or doc_type
                            res = ingest.upsert_document(
                                text,
                                title=chosen_title,
                                doc_type=chosen_type,
                                language=chosen_lang,
                                date=chosen_date,
                                source=f"upload:{f.name}",
                            )
                            replaced_msg = (
                                f" (replaced {res['replaced_existing']} old chunks)"
                                if res.get("replaced_existing")
                                else ""
                            )
                            st.success(
                                f"✓ {f.name} → **{chosen_title}** "
                                f"({res['chunks_added']} chunks){replaced_msg}"
                            )
                        except Exception as e:  # noqa: BLE001
                            st.error(f"✗ {f.name}: {e}")

        # ----- Currently indexed documents -----
        st.markdown("### Currently indexed documents")
        docs = ingest.list_documents()
        if not docs:
            st.info("No documents in the index yet.")
        else:
            for d in docs:
                cols = st.columns([4, 1, 1, 1, 1])
                cols[0].markdown(
                    f"**{d['title']}**  \n`{d['doc_type']}` · "
                    f"{d['language']} · {d['date'] or '—'} · "
                    f"source: {d['source']}"
                )
                cols[1].metric("chunks", d["chunks"])
                cols[2].caption("")  # spacer
                cols[3].caption("")
                if cols[4].button("Delete", key=f"del_{d['doc_id']}"):
                    res = ingest.delete_document(str(d["doc_id"]))
                    st.toast(
                        f"Deleted {d['title']} "
                        f"({res['chunks_deleted']} chunks).",
                        icon="🗑️",
                    )
                    st.rerun()


# =====================================================================
# MAIN — CHAT
# =====================================================================
st.title("Acme Chemical Co. — Employee Assistant")
st.caption(
    "Ask in English or Chinese. 用中英文都可以。 "
    "Try a quick-start below or type your own question."
)

EXAMPLE_QUESTIONS = {
    "policies": "What is Acme's policy on working remotely from another country?",
    "faqs": "How do I get GlobalProtect VPN access from home?",
    "onboarding": "我刚入职，第一周需要做哪些事？",
    "announcements": "What changed in the chemical safety policy recently?",
}

col1, col2, col3, col4 = st.columns(4)
quickstart_text = None
for col, key in zip([col1, col2, col3, col4], CATEGORY_LABELS.keys()):
    en_label, zh_label = CATEGORY_LABELS[key]
    if col.button(f"{en_label}\n{zh_label}", key=f"qs_{key}", use_container_width=True):
        quickstart_text = EXAMPLE_QUESTIONS[key]
        st.session_state["pending_category"] = key

if "messages" not in st.session_state:
    st.session_state.messages = []


def _render_assistant(ans: AssistantAnswer, elapsed: float, used_mode: str) -> None:
    if ans.refused:
        st.warning(ans.answer)
    else:
        st.markdown(ans.answer)
    if ans.next_steps:
        st.markdown("**Next steps**")
        for step in ans.next_steps:
            st.markdown(f"- {step}")
    if ans.escalation:
        st.info(f"**Escalation:** {ans.escalation}")
    if ans.sources:
        with st.expander(f"Sources ({len(ans.sources)})"):
            for s in ans.sources:
                meta_bits = [
                    s.title,
                    f"`{s.doc_type}`" if s.doc_type else "",
                    s.date or "",
                ]
                st.markdown("**" + " · ".join(b for b in meta_bits if b) + "**")
                if s.section:
                    st.caption(f"Section: {s.section}")
                if s.snippet:
                    st.markdown(f"> {s.snippet}")
    st.caption(f"⏱ {elapsed:.1f}s · mode: {used_mode}")


# Render existing chat history.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and isinstance(msg["content"], AssistantAnswer):
            _render_assistant(
                msg["content"], msg.get("elapsed", 0.0), msg.get("mode", "?")
            )
        else:
            st.markdown(str(msg["content"]))

# Handle new question (typed or quick-start).
typed = st.chat_input("Ask a question in English or Chinese…")
question = typed or quickstart_text

if question:
    pending_category = st.session_state.pop("pending_category", selected_category)
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner(f"Thinking via {SETTINGS.ollama_model}…"):
            t0 = time.perf_counter()
            try:
                if mode.startswith("RAG"):
                    answer = ask_rag(question, category=pending_category)
                    used_mode = f"RAG ({pending_category or 'any'})"
                else:
                    answer = ask_baseline(question)
                    used_mode = "Baseline (no-RAG)"
            except Exception as e:  # noqa: BLE001
                err = f"Error talking to the model:\n```\n{traceback.format_exc()}\n```"
                st.error(err)
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": str(e),
                        "elapsed": 0.0,
                        "mode": "error",
                    }
                )
                st.stop()
            elapsed = time.perf_counter() - t0

        _render_assistant(answer, elapsed, used_mode)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "elapsed": elapsed, "mode": used_mode}
    )

# Optional retrieval inspector.
if show_inspector and st.session_state.messages:
    last_user = next(
        (
            m["content"]
            for m in reversed(st.session_state.messages)
            if m["role"] == "user"
        ),
        None,
    )
    if last_user:
        with st.expander(
            f"🔍 Retrieval inspector — top-{SETTINGS.top_k} chunks for: {last_user!r}",
            expanded=True,
        ):
            try:
                chunks = retrieve_only(last_user, category=selected_category)
                for i, c in enumerate(chunks, 1):
                    md = c.get("metadata") or {}
                    st.markdown(
                        f"**#{i}** — distance `{c.get('distance', 0):.3f}` — "
                        f"**{md.get('title', '?')}** "
                        f"(`{md.get('doc_type', '?')}`, "
                        f"{md.get('language', '?')}, "
                        f"{md.get('date', '?')})"
                    )
                    text = c.get("text", "")
                    st.text(text[:600] + ("…" if len(text) > 600 else ""))
                    st.divider()
            except Exception as e:  # noqa: BLE001
                st.error(f"Inspector failed: {e}")
