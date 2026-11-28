import uuid
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.security import (
    JWT_ALGORITHM,
    _PRIVATE_KEY,
    create_access_token,
    create_service_token,
    decode_access_token,
    generate_client_secret,
    generate_refresh_token,
    hash_client_secret,
    hash_password,
    hash_refresh_token,
    verify_client_secret,
    verify_client_secret_or_dummy,
    verify_password,
)


def test_hash_password_roundtrip():
    hashed = hash_password("correcthorsebatterystaple")
    assert verify_password("correcthorsebatterystaple", hashed) is True


def test_hash_password_rejects_wrong_password():
    hashed = hash_password("correcthorsebatterystaple")
    assert verify_password("wrongpassword", hashed) is False


def test_hash_password_is_salted():
    # Same input, two calls -> different hashes (Argon2 embeds a random
    # salt), even though both still verify correctly.
    hash_a = hash_password("correcthorsebatterystaple")
    hash_b = hash_password("correcthorsebatterystaple")
    assert hash_a != hash_b
    assert verify_password("correcthorsebatterystaple", hash_a) is True
    assert verify_password("correcthorsebatterystaple", hash_b) is True


def test_create_and_decode_access_token_roundtrip():
    user_id = uuid.uuid4()
    token = create_access_token(user_id)
    payload = decode_access_token(token)
    assert payload["sub"] == str(user_id)
    assert "exp" in payload
    assert "iat" in payload


def test_decode_access_token_rejects_expired_token():
    user_id = uuid.uuid4()
    now = datetime.now(timezone.utc)
    expired_payload = {
        "sub": str(user_id),
        "iat": now - timedelta(minutes=20),
        "exp": now - timedelta(minutes=5),
    }
    expired_token = jwt.encode(expired_payload, _PRIVATE_KEY, algorithm=JWT_ALGORITHM)

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired_token)


def test_decode_access_token_rejects_tampered_signature():
    token = create_access_token(uuid.uuid4())

    # Flip a character mid-signature, not at the very end: base64's trailing
    # group can carry unused padding bits that get discarded on decode, so a
    # flip at the last position can occasionally be a no-op on the actual
    # signature bytes and fail to trigger the tamper this test checks for.
    header, payload, signature = token.split(".")
    mid = len(signature) // 2
    flipped_char = "A" if signature[mid] != "A" else "B"
    tampered_signature = signature[:mid] + flipped_char + signature[mid + 1 :]
    tampered = f"{header}.{payload}.{tampered_signature}"

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(tampered)


def test_generate_refresh_token_is_unique_and_high_entropy():
    token_a = generate_refresh_token()
    token_b = generate_refresh_token()
    assert token_a != token_b
    assert len(token_a) >= 32


def test_hash_refresh_token_is_deterministic_but_one_way():
    token = generate_refresh_token()
    assert hash_refresh_token(token) == hash_refresh_token(token)
    assert hash_refresh_token(token) != token


def test_create_service_token_has_client_id_not_sub():
    token = create_service_token("connectors-service")
    payload = jwt.decode(token, options={"verify_signature": False})
    assert payload["client_id"] == "connectors-service"
    assert "sub" not in payload


def test_generate_client_secret_is_unique_and_high_entropy():
    secret_a = generate_client_secret()
    secret_b = generate_client_secret()
    assert secret_a != secret_b
    assert len(secret_a) >= 32


def test_verify_client_secret_roundtrip():
    secret = generate_client_secret()
    hashed = hash_client_secret(secret)
    assert verify_client_secret(secret, hashed) is True
    assert verify_client_secret("wrong-secret", hashed) is False


def test_verify_client_secret_or_dummy_handles_missing_client():
    # No stored hash (client_id not found) must still run a real
    # comparison and fail closed, not error or short-circuit.
    assert verify_client_secret_or_dummy("anything", None) is False


def test_decode_access_token_tolerates_small_clock_differences():
    # A token issued by a clock a few seconds ahead of ours (seen after clock adjustments) is still accepted; one from
    # well beyond the leeway is not.
    user_id = uuid.uuid4()
    now = datetime.now(timezone.utc)
    ahead = {"sub": str(user_id), "iat": now + timedelta(seconds=15), "exp": now + timedelta(minutes=15)}
    assert decode_access_token(jwt.encode(ahead, _PRIVATE_KEY, algorithm=JWT_ALGORITHM))["sub"] == str(user_id)
    far_ahead = {"sub": str(user_id), "iat": now + timedelta(minutes=2), "exp": now + timedelta(minutes=17)}
    with pytest.raises(jwt.ImmatureSignatureError):
        decode_access_token(jwt.encode(far_ahead, _PRIVATE_KEY, algorithm=JWT_ALGORITHM))
