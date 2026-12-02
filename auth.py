import os
import secrets
import logging

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

logger = logging.getLogger("security")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)

USERS = {
    "alice": ("company-a", "ALICE_API_KEY"),
    "bob": ("company-a", "BOB_API_KEY"),
    "charlie": ("company-b", "CHARLIE_API_KEY"),
}


def authenticate(api_key: str | None = Depends(api_key_header)):
    matches = []

    for user, (tenant, env_key) in USERS.items():
        expected = os.getenv(env_key)

        if api_key and expected and secrets.compare_digest(
            api_key.encode(), expected.encode()
        ):
            matches.append({
                "user": user,
                "tenant": tenant
            })

    if len(matches) == 1:
        return matches[0]

    logger.warning("Authentication denied")

    raise HTTPException(
        status_code=401,
        detail="Invalid API key"
    )
