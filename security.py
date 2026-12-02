import re


def redact(text: str) -> str:
    return re.sub(
        r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
        "[REDACTED_EMAIL]",
        text
    )
