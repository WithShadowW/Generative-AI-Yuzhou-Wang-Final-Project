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
import uuid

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

from src.theme import apply_theme
apply_theme()


# =====================================================================
# CHAT SESSION HELPERS — multiple chats with history & switching
# =====================================================================
def _new_chat_id() -> str:
    return "chat_" + uuid.uuid4().hex[:8]


def _ensure_chat_state() -> None:
    """Create the chats container on first load."""
    if "chats" not in st.session_state:
        cid = _new_chat_id()
        st.session_state.chats = {
            cid: {
                "title": "新对话 · New Chat",
                "messages": [],
                "created": time.time(),
            }
        }
        st.session_state.current_chat_id = cid


def _current_chat() -> dict:
    return st.session_state.chats[st.session_state.current_chat_id]


def _new_chat() -> None:
    cid = _new_chat_id()
    st.session_state.chats[cid] = {
        "title": "新对话 · New Chat",
        "messages": [],
        "created": time.time(),
    }
    st.session_state.current_chat_id = cid


def _switch_chat(cid: str) -> None:
    if cid in st.session_state.chats:
        st.session_state.current_chat_id = cid


def _delete_chat(cid: str) -> None:
    if cid in st.session_state.chats and len(st.session_state.chats) > 1:
        del st.session_state.chats[cid]
        if st.session_state.current_chat_id == cid:
            st.session_state.current_chat_id = next(iter(st.session_state.chats))


def _autotitle_from(question: str) -> None:
    """Auto-derive a chat title from the first user message."""
    chat = _current_chat()
    is_default = chat["title"].startswith("新对话")
    if is_default and not chat["messages"]:
        chat["title"] = (question[:26] + "…") if len(question) > 26 else question


_ensure_chat_state()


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

    # ─── New Chat + history ──────────────────────────────────────
    st.divider()
    if st.button(
        "➕  新建对话  ·  New Chat",
        use_container_width=True,
        type="primary",
        help="开启一段全新对话；当前对话会保留在下方列表中，可随时切回。",
    ):
        _new_chat()
        st.rerun()

    st.subheader("聊天记录 · Chat History")
    sorted_chats = sorted(
        st.session_state.chats.items(),
        key=lambda kv: kv[1]["created"],
        reverse=True,
    )
    for cid, chat in sorted_chats:
        is_current = cid == st.session_state.current_chat_id
        prefix = "▸ " if is_current else "    "
        title = chat["title"]
        cols = st.columns([5, 1])
        if cols[0].button(
            f"{prefix}{title}",
            key=f"sel_{cid}",
            use_container_width=True,
        ):
            _switch_chat(cid)
            st.rerun()
        if cols[1].button(
            "✕",
            key=f"del_{cid}",
            help="删除此对话 · Delete this conversation",
            disabled=(len(st.session_state.chats) <= 1),
        ):
            _delete_chat(cid)
            st.rerun()

    # ─── Answer mode ──────────────────────────────────────────────
    st.divider()
    st.subheader("回答模式 · Answer Mode")
    mode = st.radio(
        "Answer source",
        options=["RAG (with retrieval)", "Baseline (no retrieval)"],
        index=0,
        label_visibility="collapsed",
        help=(
            "**RAG**（检索增强）：先在公司内部文档库中检索最相关的内容，"
            "再基于检索结果生成回答，附带原始来源引用，准确度高、可追溯。\n\n"
            "**Baseline**（无检索）：直接用模型的训练知识回答，不查阅任何文档。"
            "用于对比验证 RAG 带来的提升 —— 评分体系也以此为基线。\n\n"
            "日常使用建议保持 RAG。"
        ),
    )

    # ─── Category filter ──────────────────────────────────────────
    st.subheader("文档类别 · Category Filter")
    category_choice = st.radio(
        "Restrict retrieval to:",
        options=["(any)"] + list(CATEGORY_LABELS.keys()),
        index=0,
        label_visibility="collapsed",
        format_func=lambda k: "(any) · 全部"
        if k == "(any)"
        else f"{k} — {CATEGORY_LABELS[k][1]}",
        help=(
            "把检索范围限制在某一类文档内。例如查 IT 问题选 faqs，"
            "查公司规定选 policies。(any) 表示在所有文档中检索 —— "
            "适合开放式或跨类问题。"
        ),
    )
    selected_category = None if category_choice == "(any)" else category_choice

    # ─── Response settings (new) ──────────────────────────────────
    st.subheader("回答设置 · Response Settings")
    response_style = st.select_slider(
        "详细度 · Detail level",
        options=["简洁 Concise", "标准 Standard", "详细 Detailed"],
        value="标准 Standard",
        help=(
            "**简洁 Concise**：只展示核心答案 + 来源，省略 next steps。"
            "适合你只想快速拿到结论。\n\n"
            "**标准 Standard**（推荐）：完整答案 + 来源 + 行动建议。\n\n"
            "**详细 Detailed**：标准基础上额外展示 escalation 升级路径，"
            "适合敏感或需上报的问题。"
        ),
    )

    try:
        current_topk = int(SETTINGS.top_k)
    except Exception:  # noqa: BLE001
        current_topk = 5
    top_k = st.slider(
        "检索块数 · Top-K chunks",
        min_value=2, max_value=12, value=current_topk, step=1,
        help=(
            "RAG 在每次问答时从向量库取回的最相关文档块数量。"
            "数字越大覆盖面越广，但可能引入无关噪音稀释回答质量；"
            "3–6 通常是甜点区。改后立即生效。"
        ),
    )
    try:
        SETTINGS.top_k = top_k
    except Exception:  # noqa: BLE001
        pass

    show_inspector = st.checkbox(
        "🔍 显示检索详情 · Show retrieval inspector",
        value=False,
        help=(
            "勾选后会在最近一次提问下方展开检索面板，"
            "显示 RAG 取回的原始文档块、距离分数和元数据。"
            "用于排查『为什么模型给了这样的回答』 — 调试 RAG 质量必备。"
        ),
    )
    show_timing = st.checkbox(
        "⏱ 显示响应时间 · Show response time",
        value=True,
        help="在每条助手回答下方显示模型推理耗时（秒）+ 当前模式标签。",
    )

    # ─── Admin section ────────────────────────────────────────────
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

    # ─── Status footer ───────────────────────────────────────────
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
        f"LLM:    {SETTINGS.ollama_model} @ {SETTINGS.ollama_base_url}\n"
        f"Embed:  {SETTINGS.embedding_model}\n"
        f"top_k:  {SETTINGS.top_k}\n"
        f"chats:  {len(st.session_state.chats)}",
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
                cols[2].caption("")
                cols[3].caption("")
                if cols[4].button("Delete", key=f"del_doc_{d['doc_id']}"):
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


def _render_assistant(
    ans: AssistantAnswer,
    elapsed: float,
    used_mode: str,
    *,
    style: str = "标准 Standard",
    show_timing: bool = True,
) -> None:
    if ans.refused:
        st.warning(ans.answer)
    else:
        st.markdown(ans.answer)

    show_steps  = style != "简洁 Concise"
    show_escal  = style == "详细 Detailed"

    if show_steps and ans.next_steps:
        st.markdown("**Next steps**")
        for step in ans.next_steps:
            st.markdown(f"- {step}")
    if show_escal and ans.escalation:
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
    if show_timing:
        st.caption(f"⏱ {elapsed:.1f}s · mode: {used_mode}")


# Render existing chat history (per current chat).
chat_msgs = _current_chat()["messages"]
for msg in chat_msgs:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and isinstance(msg["content"], AssistantAnswer):
            _render_assistant(
                msg["content"],
                msg.get("elapsed", 0.0),
                msg.get("mode", "?"),
                style=response_style,
                show_timing=show_timing,
            )
        else:
            st.markdown(str(msg["content"]))

# Handle new question (typed or quick-start).
typed = st.chat_input("Ask a question in English or Chinese…")
question = typed or quickstart_text

if question:
    pending_category = st.session_state.pop("pending_category", selected_category)
    _autotitle_from(question)
    chat_msgs.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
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
                chat_msgs.append(
                    {
                        "role": "assistant",
                        "content": str(e),
                        "elapsed": 0.0,
                        "mode": "error",
                    }
                )
                st.stop()
            elapsed = time.perf_counter() - t0

        _render_assistant(
            answer, elapsed, used_mode,
            style=response_style, show_timing=show_timing,
        )

    chat_msgs.append(
        {"role": "assistant", "content": answer, "elapsed": elapsed, "mode": used_mode}
    )

# Optional retrieval inspector.
if show_inspector and chat_msgs:
    last_user = next(
        (m["content"] for m in reversed(chat_msgs) if m["role"] == "user"),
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
