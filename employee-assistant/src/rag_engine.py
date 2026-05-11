"""RAG and baseline query engines.

Public surface:
    answer = ask_rag(question, category=None) -> AssistantAnswer
    answer = ask_baseline(question)            -> AssistantAnswer
    chunks = retrieve_only(question, ...)      -> list[dict]   (debug helper)

Retrieval goes directly through `src.ingest.query()`, so any document the
admin uploaded (or deleted) is reflected on the very next request — no
restart needed.

The LLM call itself uses a thin requests-based wrapper to Ollama; this
keeps the dep tree small (no LlamaIndex needed at runtime).
"""
from __future__ import annotations

import json
import re
from typing import List, Optional

import requests

from .config import SETTINGS
from .ingest import query as retrieve_chunks
from .prompts import (
    BASELINE_SYSTEM_PROMPT,
    SMALL_TALK_SYSTEM_PROMPT,
    build_rag_system_prompt,
    build_user_message,
    detect_language,
    is_small_talk,
)
from .schema import AssistantAnswer, SourceCitation

_JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)


# ---------------------------------------------------------------------
# Ollama HTTP wrapper
# ---------------------------------------------------------------------

def _call_ollama(prompt: str) -> str:
    """Single-shot call to /api/generate. Returns the raw model text."""
    url = SETTINGS.ollama_base_url.rstrip("/") + "/api/generate"
    payload = {
        "model": SETTINGS.ollama_model,
        "prompt": prompt,
        "stream": False,
        "format": "json",  # ask Ollama to coerce output into valid JSON
        "options": {
            "temperature": SETTINGS.llm_temperature,
        },
    }
    resp = requests.post(url, json=payload, timeout=SETTINGS.llm_request_timeout)
    resp.raise_for_status()
    return resp.json().get("response", "")


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def _format_chunk(chunk: dict) -> str:
    md = chunk.get("metadata") or {}
    header = (
        f"[Source: {md.get('title', 'unknown')}"
        f" | doc_type={md.get('doc_type', '?')}"
        f" | language={md.get('language', '?')}"
        f" | date={md.get('date', '?')}]"
    )
    return f"{header}\n{chunk.get('text', '').strip()}"


def _parse_response(text: str) -> AssistantAnswer:
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].lstrip("\n")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        m = _JSON_BLOCK_RE.search(text)
        data = None
        if m:
            try:
                data = json.loads(m.group(0))
            except json.JSONDecodeError:
                data = None

    if not isinstance(data, dict):
        return AssistantAnswer(
            answer=text[:500] if text else "(empty model response)",
            sources=[],
            next_steps=[],
            escalation="Contact the People Ops or IT Service Desk for help.",
            refused=False,
        )

    sources = [SourceCitation(**s) for s in (data.get("sources") or [])]
    return AssistantAnswer(
        answer=str(data.get("answer", "")).strip(),
        sources=sources,
        next_steps=list(data.get("next_steps") or []),
        escalation=data.get("escalation"),
        refused=bool(data.get("refused", False)),
    )


# ---------------------------------------------------------------------
# Small-talk branch
# ---------------------------------------------------------------------

def _ask_small_talk(question: str, lang: str = "en") -> AssistantAnswer:
    """Friendly short reply for greetings / chit-chat.  No retrieval,
    no sources, no next_steps, no escalation."""
    prompt = (
        SMALL_TALK_SYSTEM_PROMPT
        + "\n\n"
        + build_user_message(question, context_blocks=[], lang=lang)
    )
    raw = _call_ollama(prompt)
    answer = _parse_response(raw)
    # Force clean shape — even if the model went off-script
    answer.sources = []
    answer.next_steps = []
    answer.escalation = None
    answer.refused = False
    return answer


# ---------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------

def ask_rag(question: str, category: Optional[str] = None) -> AssistantAnswer:
    """Answer with retrieval. `category` (optional) restricts to one doc_type."""
    lang = detect_language(question)

    # Casual greetings / chit-chat bypass retrieval entirely
    if is_small_talk(question):
        return _ask_small_talk(question, lang=lang)

    chunks = retrieve_chunks(question, top_k=SETTINGS.top_k, category=category)
    context_blocks = [_format_chunk(c) for c in chunks]

    prompt = (
        build_rag_system_prompt()
        + "\n\n"
        + build_user_message(question, context_blocks, lang=lang)
    )
    raw = _call_ollama(prompt)
    answer = _parse_response(raw)

    # If the model returned no sources but we did retrieve some, surface the
    # top-3 retrieved chunks anyway so the user can verify the basis.
    if not answer.sources and chunks:
        answer.sources = [
            SourceCitation(
                title=str((c.get("metadata") or {}).get("title", "unknown")),
                doc_type=(c.get("metadata") or {}).get("doc_type"),
                date=(c.get("metadata") or {}).get("date"),
                snippet=str(c.get("text", ""))[:200],
            )
            for c in chunks[:3]
        ]
    return answer


def ask_baseline(question: str) -> AssistantAnswer:
    """Same model, no retrieval. The honest comparison baseline."""
    lang = detect_language(question)

    # Casual greetings / chit-chat skip the business-style prompt too
    if is_small_talk(question):
        return _ask_small_talk(question, lang=lang)

    prompt = (
        BASELINE_SYSTEM_PROMPT
        + "\n\n"
        + build_user_message(question, context_blocks=[], lang=lang)
    )
    raw = _call_ollama(prompt)
    answer = _parse_response(raw)
    answer.sources = []  # baseline must not claim sources
    return answer


def retrieve_only(question: str, category: Optional[str] = None) -> List[dict]:
    """Inspection helper: raw retrieval, no LLM call."""
    return retrieve_chunks(question, top_k=SETTINGS.top_k, category=category)
