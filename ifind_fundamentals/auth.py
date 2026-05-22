"""Credential loading for iFind without exposing secrets."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from .errors import CredentialError


@dataclass(frozen=True)
class Credentials:
    username: str
    password: str


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_dotenv_if_available(root: Path | None = None) -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return

    base = root or project_root()
    load_dotenv(base / ".env", override=False)


def load_credentials(credentials_file: Path | None = None) -> Credentials:
    """Load credentials from environment first, then a local credential file.

    The credential file supports either key/value lines such as
    IFIND_USERNAME=... and IFIND_PASSWORD=..., or exactly two non-empty lines
    where the first line is the username and the second line is the password.
    The actual values are never included in exceptions.
    """

    root = project_root()
    load_dotenv_if_available(root)

    username = os.getenv("IFIND_USERNAME")
    password = os.getenv("IFIND_PASSWORD")
    if username and password:
        return Credentials(username=username, password=password)

    path = credentials_file or (root / "user_name_password.txt")
    if not path.exists():
        raise CredentialError(
            "iFind credentials are not configured. Set IFIND_USERNAME and "
            "IFIND_PASSWORD, or provide user_name_password.txt in the project root."
        )

    parsed = _parse_credentials_file(path)
    if parsed:
        return parsed

    raise CredentialError(
        "iFind credentials are not configured or user_name_password.txt has an "
        "unsupported format."
    )


def _parse_credentials_file(path: Path) -> Credentials | None:
    raw_lines = path.read_text(encoding="utf-8-sig").splitlines()
    lines = [line.strip() for line in raw_lines if line.strip()]
    if not lines:
        return None

    values: dict[str, str] = {}
    for line in lines:
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip().lower()] = value.strip().strip('"').strip("'")

    username = (
        values.get("ifind_username")
        or values.get("username")
        or values.get("user")
        or values.get("account")
    )
    password = values.get("ifind_password") or values.get("password") or values.get("pwd")
    if username and password:
        return Credentials(username=username, password=password)

    if len(lines) == 2 and all("=" not in line for line in lines):
        return Credentials(username=lines[0], password=lines[1])

    if len(lines) == 1 and "=" not in lines[0]:
        match = re.split(r"[\s,，]+", lines[0], maxsplit=1)
        if len(match) == 2 and all(match):
            return Credentials(username=match[0], password=match[1])

    return None
