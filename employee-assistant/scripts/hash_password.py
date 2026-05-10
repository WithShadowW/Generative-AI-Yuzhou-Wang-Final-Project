"""Generate a bcrypt hash for the admin password.

Usage:
    python scripts/hash_password.py
    (you will be prompted; the password is not echoed)

Then copy the printed line into your .env file.
"""
from __future__ import annotations

import getpass
import sys

try:
    import bcrypt
except ImportError:
    sys.stderr.write(
        "bcrypt is not installed. Run `pip install -r requirements.txt` first.\n"
    )
    sys.exit(1)


def main() -> None:
    pw1 = getpass.getpass("Admin password: ")
    if not pw1:
        sys.stderr.write("Empty password rejected.\n")
        sys.exit(1)
    pw2 = getpass.getpass("Confirm: ")
    if pw1 != pw2:
        sys.stderr.write("Passwords do not match.\n")
        sys.exit(1)

    h = bcrypt.hashpw(pw1.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    print()
    print("Add this line to your .env file:")
    print(f"ADMIN_PASSWORD_HASH={h}")


if __name__ == "__main__":
    main()
