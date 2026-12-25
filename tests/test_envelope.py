"""The engine's refusal, read the same way on both sides of its format change.

The engine answered ``{"error": <sentence>, "reason": ...}`` and is moving to
``{"error": <kind>, "message": <sentence>, "status": ..., "reason": ...}``.
Every reader takes the sentence from ``message`` first and ``error`` only as a
fallback, and the code from ``reason`` only — so a customer is never shown
``bad_request``, whichever engine answered.

Here, the parser. The terminal's reading is tested in lisaba-saas-client, the
servers' where they read it. No HTTP client is installed: a response
is a double with ``status_code``, ``text`` and ``json()``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import pytest
from lisaba_envelope import (
    describe_engine_refusal,
    engine_reason,
    engine_refusal_text,
    response_body,
)

SENTENCE = "This provider cannot cancel at the end of the period."
REASON = "provider_cannot_cancel_at_period_end"

LEGACY = {"error": SENTENCE, "reason": REASON}
ENVELOPE = {
    "error": "bad_request",
    "message": SENTENCE,
    "status": 400,
    "reason": REASON,
}
BOTH = pytest.mark.parametrize("body", [LEGACY, ENVELOPE], ids=["legacy", "envelope"])


@dataclass
class _Response:
    status_code: int
    text: str

    def json(self):
        return json.loads(self.text)


def _answer(status: int, body) -> _Response:
    return _Response(status, json.dumps(body))


@BOTH
def test_the_sentence_and_the_code_come_out_of_either_shape(body):
    assert engine_refusal_text(body) == SENTENCE
    assert engine_reason(body) == REASON


def test_message_wins_over_error():
    assert engine_refusal_text({"error": "bad_request", "message": "Said."}) == "Said."


def test_error_is_never_promoted_to_a_code():
    assert engine_reason({"error": "bad_request", "message": "Said."}) is None
    assert engine_reason(LEGACY | {"reason": ""}) is None


def test_a_structured_detail_is_not_a_sentence():
    body = {"detail": [{"loc": ["body", "x"], "msg": "missing"}]}
    assert engine_refusal_text(body, "fallback") == "fallback"
    assert engine_refusal_text({"detail": "Not Found"}) == "Not Found"
    assert engine_refusal_text(None, "fallback") == "fallback"
    assert engine_refusal_text(["not", "a", "dict"], "fallback") == "fallback"


@BOTH
def test_described_for_a_log(body):
    text = describe_engine_refusal(_answer(400, body))
    assert text == f"HTTP 400: {SENTENCE} [{REASON}]"
    assert "bad_request" not in text


def test_a_body_that_is_not_json_is_kept_short():
    resp = _Response(502, "<html>" + "x" * 1000)
    assert response_body(resp) is None
    text = describe_engine_refusal(resp, limit=20)
    assert text.startswith("HTTP 502: <html>") and len(text) < 40
