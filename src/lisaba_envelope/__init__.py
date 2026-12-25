"""Reading a refusal from the licensing engine and the gateways, in one place.

**The change this absorbs.** The engine answered a refusal as
``{"error": <sentence>, "reason": <code>}``. It is moving to the envelope the
gateways already use — ``{"error": <kind>, "message": <sentence>,
"status": <int>, "reason": <code>}`` — in two steps: first ``message`` and
``status`` are ADDED with ``error`` still the sentence, then ``error`` becomes a
kind such as ``bad_request``. A reader that took ``error`` as the sentence would
then show a customer ``bad_request``.

So, everywhere an engine body is read:

* the sentence comes from ``message``, and only failing that from ``error``
  (``detail`` too, for a FastAPI body that never went through an envelope);
* the code a caller branches on comes from ``reason`` and from nothing else —
  never from ``error``, which is a kind for logs and, on the old engine, prose.

**Why a distribution of its own, depending on nothing.** The terminal client
(lisaba-saas-client) and the servers read the same envelope. It lived in the
terminal client, so the
servers required a terminal library — click, a browser opener, a loopback
listener — for these few functions. A response here is anything with
``status_code``, ``text`` and ``json()``: no HTTP client, no web framework.
"""


from __future__ import annotations

from typing import Any, Protocol

__all__ = [
    "Response",
    "describe_engine_refusal",
    "engine_reason",
    "engine_refusal_text",
    "response_body",
]

#: Where the sentence is looked for, in order. `message` is the new engine and
#: every gateway; `detail` is a bare FastAPI body; `error` is the old engine,
#: where it was the sentence — last, because on the new one it is a kind.
_SENTENCE_KEYS = ("message", "detail", "error")


class Response(Protocol):
    """What is read of a response: httpx's and requests' both have it."""

    status_code: int
    text: str

    def json(self) -> Any: ...


def engine_refusal_text(body: Any, default: str = "") -> str:
    """The sentence for a person out of a refusal body, or *default*.

    Only a non-empty string counts: FastAPI's ``detail`` can be a list of field
    errors, and printing that structure is not a sentence.
    """
    if isinstance(body, dict):
        for key in _SENTENCE_KEYS:
            value = body.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
    return default


def engine_reason(body: Any) -> str | None:
    """The stable refusal code, or ``None`` where the refusal has none yet.

    Absent is honest. ``error`` is never promoted to a code: on the old engine it
    is a sentence, on the new one a kind shared by every refusal of a status.
    """
    if isinstance(body, dict):
        reason = body.get("reason")
        if isinstance(reason, str) and reason.strip():
            return reason.strip()
    return None


def response_body(resp: Response) -> Any:
    """The decoded body, or ``None`` when it is not JSON."""
    try:
        return resp.json()
    except ValueError:
        return None


def describe_engine_refusal(resp: Response, *, limit: int = 300) -> str:
    """``HTTP 400: <sentence> [<reason>]`` — for an exception or a log line.

    A body that is not JSON did not come from the engine's own handlers (an edge
    page, a proxy); its text is kept, cut short, because it is all there is.
    """
    body = response_body(resp)
    sentence = engine_refusal_text(body)
    if not sentence and body is None:
        sentence = (resp.text or "").strip()[:limit]
    reason = engine_reason(body)
    text = f"HTTP {resp.status_code}"
    if sentence:
        text += f": {sentence}"
    if reason:
        text += f" [{reason}]"
    return text
