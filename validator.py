"""
email-validator
Validate and clean email addresses — syntax check, MX lookup, bulk CSV support.
Usage:
  python validator.py test@example.com
  python validator.py emails.csv
"""

import re
import sys
import csv
import json
import socket
from pathlib import Path


EMAIL_REGEX = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)

DISPOSABLE_DOMAINS = {
    "mailinator.com", "guerrillamail.com", "10minutemail.com",
    "tempmail.com", "throwaway.email", "fakeinbox.com",
    "yopmail.com", "sharklasers.com", "guerrillamailblock.com",
    "trashmail.com", "spamgourmet.com", "dispostable.com",
}


def check_syntax(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email.strip()))


def check_mx(domain: str) -> bool:
    try:
        socket.getaddrinfo(domain, None)
        return True
    except socket.gaierror:
        return False


def is_disposable(domain: str) -> bool:
    return domain.lower() in DISPOSABLE_DOMAINS


def validate(email: str, check_dns: bool = True) -> dict:
    email = email.strip().lower()
    result = {
        "email": email,
        "syntax_ok": False,
        "domain": None,
        "mx_ok": None,
        "disposable": None,
        "valid": False,
        "reason": "",
    }

    if not check_syntax(email):
        result["reason"] = "invalid syntax"
        return result

    result["syntax_ok"] = True
    domain = email.split("@")[1]
    result["domain"] = domain

    if is_disposable(domain):
        result["disposable"] = True
        result["reason"] = "disposable email domain"
        return result

    result["disposable"] = False

    if check_dns:
        mx = check_mx(domain)
        result["mx_ok"] = mx
        if not mx:
            result["reason"] = "domain does not resolve"
            return result

    result["valid"] = True
    result["reason"] = "ok"
    return result


def validate_file(filepath: str):
    results = []
    with open(filepath, encoding="utf-8") as f:
        if filepath.endswith(".csv"):
            reader = csv.reader(f)
            emails = [row[0] for row in reader if row]
        else:
            emails = [line.strip() for line in f if line.strip()]

    print(f"validating {len(emails)} emails...\n")
    valid = invalid = 0

    for email in emails:
        r = validate(email)
        symbol = "✓" if r["valid"] else "✗"
        print(f"  {symbol}  {email:<40}  {r['reason']}")
        results.append(r)
        if r["valid"]: valid += 1
        else: invalid += 1

    print(f"\nvalid: {valid}  |  invalid: {invalid}  |  total: {len(emails)}")

    out = Path(filepath).stem + "_validated.json"
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"results saved: {out}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python validator.py <email_or_file>")
        sys.exit(1)

    arg = sys.argv[1]

    if Path(arg).exists():
        validate_file(arg)
    else:
        r = validate(arg)
        for k, v in r.items():
            print(f"  {k:<12}: {v}")


if __name__ == "__main__":
    main()
