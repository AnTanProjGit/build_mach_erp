#!/usr/bin/env python3
"""
SpecialTech AI ERP — Helper script to set initial passwords for all users.

Usage:
    python scripts/set_initial_passwords.py

Environment variables:
    API_BASE_URL  — FastAPI base URL (default: http://localhost:8000/api/v1)
    SETUP_TOKEN   — BOOTSTRAP_SETUP_TOKEN from .env
"""

import json
import sys
import urllib.request
import urllib.error

API_BASE_URL = "http://localhost:8000/api/v1"
SETUP_TOKEN = ""  # Set your BOOTSTRAP_SETUP_TOKEN here or via env var

USERS = [
    ("admin@specialtech.ru", "admin"),
    ("director@specialtech.ru", "top_manager"),
    ("fm.msk@specialtech.ru", "fleet_manager"),
    ("fm.kzn@specialtech.ru", "fleet_manager"),
    ("lawyer@specialtech.ru", "lawyer"),
    ("accountant@specialtech.ru", "accountant"),
    ("sokolov.driver@specialtech.ru", "driver"),
]


def set_password(email: str, password: str, token: str) -> dict:
    """Call bootstrap-password endpoint."""
    url = f"{API_BASE_URL}/auth/bootstrap-password"
    payload = {
        "email": email,
        "new_password": password,
        "setup_token": token,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return {"error": f"HTTP {e.code}: {body}"}


def main() -> None:
    global SETUP_TOKEN
    import os

    SETUP_TOKEN = os.getenv("SETUP_TOKEN", SETUP_TOKEN)
    if not SETUP_TOKEN:
        SETUP_TOKEN = input("Enter BOOTSTRAP_SETUP_TOKEN: ").strip()

    if not SETUP_TOKEN:
        print("❌ SETUP_TOKEN is required. Set it via env var or prompt.")
        sys.exit(1)

    # Ask for default password
    default_password = input("Enter default password for all users (default: ChangeMe123!): ").strip() or "ChangeMe123!"

    print(f"\n🔐 Setting passwords for {len(USERS)} users...")
    print(f"   API: {API_BASE_URL}")
    print()

    results = []
    for email, role in USERS:
        result = set_password(email, default_password, SETUP_TOKEN)
        status = "✅" if result.get("success") else "❌"
        results.append((email, role, status, result))
        print(f"  {status} {email} ({role})")

    # Summary
    success_count = sum(1 for _, _, s, _ in results if s == "✅")
    print(f"\n{'='*60}")
    print(f"  Done: {success_count}/{len(USERS)} passwords set successfully")
    if success_count < len(USERS):
        print("\nFailed users:")
        for email, role, status, result in results:
            if status == "❌":
                print(f"  - {email}: {result.get('error', 'Unknown error')}")
        sys.exit(1)

    print(f"\n💡 All passwords set to: {default_password}")
    print(f"   Change them after first login via /api/v1/auth/register (admin only)")


if __name__ == "__main__":
    main()
