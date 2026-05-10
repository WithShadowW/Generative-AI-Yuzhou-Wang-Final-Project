"""ChromaDB-backed document store with stable IDs, upsert, delete, and list.

Design notes
------------
- Each *logical* document is identified by a deterministic `doc_id` derived
  from its title + doc_type + language. Re-uploading the same logical
  document REPLACES the old chunks instead of appending duplicates.
- Original file bytes are NEVER persisted. We extract text in memory
  (see file_extract.py), chunk it, embed, and store only:
    chunk_id, chunk_text, embedding, metadata
- Embeddings come from a sentence-transformers model (default bge-m3).
  Chroma's SentenceTransformerEmbeddingFunction handles the embedding for
  both insertion and querying — same model on both sides.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from .config import DOC_TYPES, SETTINGS
from .file_extract import parse_front_matter


# --------------------------------------------------------------------------
# ID and chunking helpers
# --------------------------------------------------------------------------

def _slugify(s: str, max_len: int = 60) -> str:
    """Make a string safe for use as part of an ID. Keeps CJK characters."""
    s = unicodedata.normalize("NFKC", s).strip().lower()
    # Replace whitespace and ASCII punctuation runs with underscores;
    # preserve letters, digits, CJK characters, and a few separators.
    s = re.sub(r"[^\w一-鿿]+", "_", s, flags=re.UNICODE)
    s = s.strip("_")
    return s[:max_len] or "doc"


def doc_id_for(title: str, doc_type: str, language: str) -> str:
    """Deterministic logical-document id. Same inputs → same id → upsert wins."""
    return f"{doc_type}__{_slugify(title)}__{language}"


def _split_into_chunks(text: str, max_chars: int = 1200, overlap: int = 150) -> List[str]:
    """Sentence-aware chunker that handles both English and Chinese punctuation.

    Not as fancy as LlamaIndex's tokenizer-aware splitter, but bge-m3 has a
    long context (8192) so character-level chunking is plenty good in
    practice, and it's dependency-free.
    """
    text = text.strip()
    if not text:
        return []
    # Split on sentence enders in English/Chinese, keeping the delimiter.
    sentences = re.split(r"(?<=[.!?。！？])\s+|(?<=[\n])", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks: List[str] = []
    current = ""
    for s in sentences:
        if len(current) + len(s) + 1 > max_chars and current:
            chunks.append(current.strip())
            # Carry over the tail of the previous chunk for context overlap.
            tail = current[-overlap:] if overlap > 0 else ""
            current = (tail + " " + s).strip()
        else:
            current = (current + " " + s).strip() if current else s
    if current:
        chunks.append(current.strip())
    return chunks


# --------------------------------------------------------------------------
# Chroma collection access
# --------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _client() -> chromadb.api.ClientAPI:
    SETTINGS.chroma_path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(SETTINGS.chroma_path))


@lru_cache(maxsize=1)
def _embedding_function():
    """One sentence-transformers model loaded once and reused."""
    return SentenceTransformerEmbeddingFunction(model_name=SETTINGS.embedding_model)


def get_collection():
    """Return the (lazy-created) Chroma collection.

    Note: we deliberately do NOT cache this object as a module-global, since
    Chroma collections need to be re-fetched after a delete-collection call.
    """
    return _client().get_or_create_collection(
        name=SETTINGS.chroma_collection,
        embedding_function=_embedding_function(),
        metadata={"hnsw:space": "cosine"},
    )


# --------------------------------------------------------------------------
# Public API: upsert / delete / list / query
# --------------------------------------------------------------------------

def upsert_document(
    text: str,
    *,
    title: str,
    doc_type: str,
    language: str = "en",
    date: str = "",
    source: str = "upload",
    extra_meta: Optional[Dict[str, str]] = None,
) -> Dict[str, object]:
    """Store/update a logical document. Old chunks for this doc_id are wiped first.

    Returns a small summary dict so the UI can report what happened.
    """
    if doc_type not in DOC_TYPES:
        raise ValueError(f"doc_type must be one of {DOC_TYPES}, got {doc_type!r}")
    title = (title or "").strip()
    if not title:
        raise ValueError("title is required")

    doc_id = doc_id_for(title, doc_type, language)
    coll = get_collection()

    # Idempotent replace: delete all existing chunks for this doc_id first.
    existing = coll.get(where={"doc_id": doc_id})
    replaced = len(existing["ids"]) if existing and existing.get("ids") else 0
    if replaced:
        coll.delete(ids=existing["ids"])

    chunks = _split_into_chunks(text)
    if not chunks:
        return {
            "doc_id": doc_id,
            "title": title,
            "chunks_added": 0,
            "replaced_existing": replaced,
            "warning": "No text extracted — nothing was indexed.",
        }

    ids = [f"{doc_id}::chunk_{i:03d}" for i in range(len(chunks))]
    base_meta = {
        "doc_id": doc_id,
        "title": title,
        "doc_type": doc_type,
        "language": language,
        "date": date,
        "source": source,
        "total_chunks": len(chunks),
    }
    if extra_meta:
        base_meta.update({k: str(v) for k, v in extra_meta.items()})

    metadatas = [{**base_meta, "chunk_index": i} for i in range(len(chunks))]
    coll.upsert(ids=ids, documents=chunks, metadatas=metadatas)

    return {
        "doc_id": doc_id,
        "title": title,
        "chunks_added": len(chunks),
        "replaced_existing": replaced,
    }


def delete_document(doc_id: str) -> Dict[str, object]:
    """Delete every chunk belonging to the given logical document."""
    coll = get_collection()
    existing = coll.get(where={"doc_id": doc_id})
    n = len(existing["ids"]) if existing and existing.get("ids") else 0
    if n:
        coll.delete(ids=existing["ids"])
    return {"doc_id": doc_id, "chunks_deleted": n}


def list_documents() -> List[Dict[str, object]]:
    """Group chunks by doc_id and return one row per logical document."""
    coll = get_collection()
    raw = coll.get()  # all rows; small for course scale
    docs: Dict[str, Dict[str, object]] = {}
    for meta in raw.get("metadatas") or []:
        if not meta:
            continue
        did = meta.get("doc_id")
        if not did:
            continue
        if did not in docs:
            docs[did] = {
                "doc_id": did,
                "title": meta.get("title", "(untitled)"),
                "doc_type": meta.get("doc_type", "?"),
                "language": meta.get("language", "?"),
                "date": meta.get("date", ""),
                "source": meta.get("source", "?"),
                "chunks": 0,
            }
        docs[did]["chunks"] = int(docs[did]["chunks"]) + 1
    return sorted(
        docs.values(),
        key=lambda d: (str(d["doc_type"]), str(d["title"]).lower()),
    )


def collection_count() -> int:
    """Number of chunks currently stored — handy for the sidebar status line."""
    return get_collection().count()


def query(
    question: str,
    *,
    top_k: int = 5,
    category: Optional[str] = None,
) -> List[Dict[str, object]]:
    """Retrieve the top-k most relevant chunks, optionally filtered by category."""
    coll = get_collection()
    where = {"doc_type": category} if category else None
    res = coll.query(
        query_texts=[question],
        n_results=top_k,
        where=where,
    )
    if not res["ids"] or not res["ids"][0]:
        return []
    out: List[Dict[str, object]] = []
    for i in range(len(res["ids"][0])):
        out.append(
            {
                "id": res["ids"][0][i],
                "text": res["documents"][0][i],
                "metadata": res["metadatas"][0][i] or {},
                "distance": float(res["distances"][0][i])
                if res.get("distances")
                else 0.0,
            }
        )
    return out


# --------------------------------------------------------------------------
# Seed: load the bundled markdown corpus on first launch
# --------------------------------------------------------------------------

def seed_from_data_dir(data_dir: Optional[Path] = None) -> List[Dict[str, object]]:
    """Walk data/<doc_type>/*.md once and upsert each as a logical document.

    Idempotent: re-running just replaces the seed chunks (admin deletions
    elsewhere are NOT undone, since we only touch documents that exist on
    disk under data/).
    """
    data_dir = data_dir or SETTINGS.data_dir
    results: List[Dict[str, object]] = []
    for doc_type in DOC_TYPES:
        type_dir = data_dir / doc_type
        if not type_dir.exists():
            continue
        for md_path in sorted(type_dir.glob("*.md")):
            raw = md_path.read_text(encoding="utf-8")
            meta, body = parse_front_matter(raw)
            res = upsert_document(
                body,
                title=meta.get("title", md_path.stem),
                doc_type=meta.get("doc_type", doc_type),
                language=meta.get("language", "en"),
                date=meta.get("date", ""),
                source="seed",
                extra_meta={"version": meta.get("version", "")},
            )
            results.append(res)
    return results


def ensure_seeded() -> bool:
    """If the collection is empty, seed it from data/. Returns True if it seeded."""
    if collection_count() == 0:
        seed_from_data_dir()
        return True
    return False
