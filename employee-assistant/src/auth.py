"""Single-admin password authentication for the Streamlit UI.

The password itself is never stored anywhere — only its bcrypt hash, which
is read from the ADMIN_PASSWORD_HASH environment variable. Use the helper
script `python scripts/hash_password.py` to generate a hash interactively.

Login state lives in `st.session_state["is_admin"]`, so a Streamlit page
reload re-checks the password (acceptable for a course-scale tool).
"""
from __future__ import annotations

import bcrypt
import streamlit as st

from .config import SETTINGS


_SESSION_KEY = "is_admin"


def is_admin() -> bool:
    """True iff this Streamlit session has logged in as admin."""
    return bool(st.session_state.get(_SESSION_KEY, False))


def is_configured() -> bool:
    """True iff an ADMIN_PASSWORD_HASH was set in the environment."""
    return bool(SETTINGS.admin_password_hash.strip())


def login(password: str) -> bool:
    """Verify the supplied password against the stored bcrypt hash.

    Returns True on success and flips the session into admin mode.
    Always returns False if the env var was not configured — callers
    should call `is_configured()` first to show a friendly setup hint.
    """
    if not is_configured():
        return False
    try:
        ok = bcrypt.checkpw(
            password.encode("utf-8"),
            SETTINGS.admin_password_hash.encode("utf-8"),
        )
    except (ValueError, TypeError):
        ok = False
    if ok:
        st.session_state[_SESSION_KEY] = True
    return ok


def logout() -> None:
    st.session_state[_SESSION_KEY] = False
