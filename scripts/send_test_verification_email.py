import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.api.config.env import load_env_file
from security.email_verification_security import send_verification_code


def main() -> int:
    load_env_file()
    if len(sys.argv) != 2:
        print("Usage: python scripts/send_test_verification_email.py user@example.com")
        return 2

    email = sys.argv[1].strip()
    code = "123456"
    send_verification_code(email, code)
    print(f"Sent test verification email to {email}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
