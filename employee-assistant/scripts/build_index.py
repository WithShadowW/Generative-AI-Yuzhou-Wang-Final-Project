"""CLI: seed the Chroma index from data/, or wipe and re-seed.

Usage:
    python scripts/build_index.py            # idempotent — only seeds if empty
    python scripts/build_index.py --force    # wipe collection and re-seed
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import ingest  # noqa: E402
from src.config import SETTINGS  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--force",
        action="store_true",
        help="Wipe the collection first, then re-seed from data/.",
    )
    args = parser.parse_args()

    print(f"Embedding model:   {SETTINGS.embedding_model}")
    print(f"Chroma path:       {SETTINGS.chroma_path}")
    print(f"Chroma collection: {SETTINGS.chroma_collection}")
    print(f"Data dir:          {SETTINGS.data_dir}")
    print()

    if args.force:
        # Drop and recreate the collection.
        client = ingest._client()  # noqa: SLF001 — internal helper, fine here
        try:
            client.delete_collection(SETTINGS.chroma_collection)
            print(f"Deleted existing collection '{SETTINGS.chroma_collection}'.")
        except Exception:  # noqa: BLE001
            pass
        # Touch the collection to recreate it.
        ingest.get_collection()

    if ingest.collection_count() > 0 and not args.force:
        print(
            f"Collection already has {ingest.collection_count()} chunks. "
            "Skipping seed (use --force to rebuild)."
        )
        return

    print("Seeding from data/ ...")
    results = ingest.seed_from_data_dir()
    for r in results:
        print(
            f"  + {r['title']:60s}  "
            f"chunks={r['chunks_added']:3d}  "
            f"replaced={r.get('replaced_existing', 0)}"
        )
    print(f"\nDone. {ingest.collection_count()} chunks total.")


if __name__ == "__main__":
    main()
