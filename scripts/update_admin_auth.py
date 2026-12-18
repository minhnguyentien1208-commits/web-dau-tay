#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Update Admin credentials (PBKDF2-HMAC-SHA256) in data/admin_config.json.
Reads credentials from CLI flags (--user / --password), environment variables
(ADMIN_USER / ADMIN_PASS), or interactive terminal prompts.
Never writes plaintext passwords to web-served files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
ADMIN_CONFIG_PATH = ROOT_DIR / "data" / "admin_config.json"
DEFAULT_ITERATIONS = 120000


def compute_pbkdf2_hex(password: str, salt: str, iterations: int) -> str:
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
        dklen=32,
    )
    return dk.hex()


def prompt_password(prompt: str) -> str:
    if os.name == "nt" and sys.stdin is not None and sys.stdin.isatty():
        try:
            import msvcrt

            sys.stdout.write(prompt)
            sys.stdout.flush()
            chars: list[str] = []
            while True:
                ch = msvcrt.getwch()
                if ch in ("\r", "\n"):
                    sys.stdout.write("\n")
                    sys.stdout.flush()
                    return "".join(chars)
                if ch == "\x03":
                    raise KeyboardInterrupt
                if ch in ("\b", "\x7f"):
                    if chars:
                        chars.pop()
                        sys.stdout.write("\b \b")
                        sys.stdout.flush()
                    continue
                if ch in ("\x00", "\xe0"):
                    msvcrt.getwch()
                    continue
                if ord(ch) >= 32:
                    chars.append(ch)
                    sys.stdout.write("*")
                    sys.stdout.flush()
        except Exception:
            pass
    return input(prompt).rstrip("\r\n")


def resolve_credentials(args: argparse.Namespace) -> tuple[str, str]:
    username = (args.user or os.environ.get("ADMIN_USER") or "").strip()
    password = args.password if args.password is not None else os.environ.get("ADMIN_PASS", "")

    if not username:
        username = input("Nhap ten tai khoan Admin moi (it nhat 3 ky tu, khong dau cach): ").strip()

    if len(username) < 3 or any(ch.isspace() for ch in username):
        raise ValueError("Tai khoan Admin phai dai it nhat 3 ky tu va khong chua khoang trang.")

    if not password:
        password = prompt_password("Nhap mat khau Admin moi (it nhat 4 ky tu, hien * khi go): ")
        confirm = prompt_password("Nhap lai mat khau Admin moi de xac nhan: ")
        if password != confirm:
            raise ValueError("Mat khau nhap lai khong khop.")

    if len(password) < 4:
        raise ValueError("Mat khau Admin phai dai it nhat 4 ky tu.")

    return username, password


def main() -> int:
    parser = argparse.ArgumentParser(description="Cap nhat tai khoan va mat khau trang Admin.")
    parser.add_argument("--user", help="Ten tai khoan Admin")
    parser.add_argument("--password", help="Mat khau Admin")
    parser.add_argument("--iterations", type=int, default=DEFAULT_ITERATIONS, help="So vong PBKDF2")
    args = parser.parse_args()

    try:
        username, password = resolve_credentials(args)
    except ValueError as exc:
        print(f"[LOI] {exc}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\n[HUY] Da huy cap nhat tai khoan Admin.", file=sys.stderr)
        return 1

    iterations = max(10000, int(args.iterations or DEFAULT_ITERATIONS))
    salt = secrets.token_hex(16)
    password_hash = compute_pbkdf2_hex(password, salt, iterations)
    updated_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    payload = {
        "username": username,
        "salt": salt,
        "iterations": iterations,
        "passwordHash": password_hash,
        "algorithm": "PBKDF2-SHA256",
        "updatedAt": updated_at,
    }

    ADMIN_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ADMIN_CONFIG_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"[OK] Da cap nhat tai khoan Admin: '{username}'")
    print(f"[OK] Da luu ma bam an toan (PBKDF2-SHA256) vao: {ADMIN_CONFIG_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
