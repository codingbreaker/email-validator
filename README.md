# email-validator

Validate and clean email addresses. Checks syntax, DNS resolution, and disposable domains.

## Usage

```bash
python validator.py test@example.com         # single email
python validator.py emails.csv               # bulk validation from file
```

## Checks performed

| Check | Description |
|-------|-------------|
| Syntax | RFC-compliant regex validation |
| Disposable | Detects known throwaway email providers |
| DNS/MX | Verifies domain actually resolves |

## Output

```
  ✓  hello@github.com                      ok
  ✗  fake@mailinator.com                   disposable email domain
  ✗  nobody@notareaaldomain123.xyz          domain does not resolve
```

Bulk results are saved to `<filename>_validated.json`.

## Requirements

Python 3.8+ — no external dependencies.
