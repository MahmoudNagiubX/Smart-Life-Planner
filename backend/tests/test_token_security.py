"""Access tokens and Apple identity tokens, checked with real signatures."""

import json
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

from app.api.v1.auth import APPLE_ISSUER, _verify_apple_identity_token
from app.core.config import settings
from app.core.security import create_access_token, decode_access_token

AUDIENCE = "com.example.planner"


def _key(kid="key-1"):
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private.public_key()))
    return private, {**public, "kid": kid, "alg": "RS256", "use": "sig"}


def _apple_token(private, **changes):
    claims = {
        "iss": APPLE_ISSUER,
        "aud": AUDIENCE,
        "sub": "apple-user",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        **changes,
    }
    return jwt.encode(claims, private, algorithm="RS256", headers={"kid": "key-1"})


def test_access_token_round_trip():
    assert decode_access_token(create_access_token("user-1")) == "user-1"


@pytest.mark.parametrize("token", ["", "not-a-token"])
def test_malformed_access_token_is_rejected(token):
    assert decode_access_token(token) is None


def test_expired_or_forged_access_token_is_rejected():
    now = datetime.now(timezone.utc)
    expired = jwt.encode({"sub": "u", "exp": now - timedelta(minutes=1)}, settings.SECRET_KEY, algorithm="HS256")
    forged = jwt.encode({"sub": "u", "exp": now + timedelta(minutes=5)}, "x" * 32, algorithm="HS256")
    unsigned = jwt.encode({"sub": "u"}, None, algorithm="none")
    assert [decode_access_token(token) for token in (expired, forged, unsigned)] == [None, None, None]


def test_valid_apple_token_is_accepted():
    private, public = _key()
    claims = _verify_apple_identity_token(_apple_token(private), [public], AUDIENCE)
    assert claims["sub"] == "apple-user"


@pytest.mark.parametrize(
    "changes",
    [
        {"aud": "com.example.other"},
        {"iss": "https://example.com"},
        {"exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
    ],
)
def test_apple_token_with_wrong_claims_is_rejected(changes):
    private, public = _key()
    with pytest.raises(HTTPException) as error:
        _verify_apple_identity_token(_apple_token(private, **changes), [public], AUDIENCE)
    assert error.value.status_code == 400


def test_apple_token_signed_by_another_key_is_rejected():
    _, public = _key()
    attacker, _ = _key()
    with pytest.raises(HTTPException) as error:
        _verify_apple_identity_token(_apple_token(attacker), [public], AUDIENCE)
    assert error.value.status_code == 400
