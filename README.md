# lisaba-envelope

Reads the error envelope a licensing engine or a product gateway answers with:
the sentence to show a person, and the code a program branches on. It depends
on nothing, not even an HTTP client: a response is anything with
`status_code`, `text` and `json()` (httpx's, requests', a test double).

```bash
pip install lisaba-envelope
```

Python 3.12, 3.13 and 3.14.

## Example

```python
import json

from lisaba_envelope import describe_engine_refusal, engine_reason, engine_refusal_text

body = {
    "error": "bad_request",
    "message": "This licence key has expired.",
    "status": 400,
    "reason": "licence_expired",
}
print(engine_refusal_text(body))   # This licence key has expired.
print(engine_reason(body))         # licence_expired


class Response:
    """What httpx and requests both provide."""

    status_code = 400
    text = '{"error": "This licence key has expired.", "reason": "licence_expired"}'

    def json(self):
        return json.loads(self.text)


print(describe_engine_refusal(Response()))   # HTTP 400: This licence key has expired. [licence_expired]
```

## API

| Name | Returns |
|---|---|
| `engine_refusal_text(body, default="")` | The sentence for a person: the first non-empty string among `message`, `detail` (a bare FastAPI body) and `error` (the older envelope), stripped; otherwise `default` |
| `engine_reason(body)` | The stable code from `reason`, stripped, or `None`. Never taken from `error` |
| `response_body(resp)` | `resp.json()`, or `None` when the body is not JSON |
| `describe_engine_refusal(resp, *, limit=300)` | `HTTP <status>: <sentence> [<reason>]`, for an exception or a log line. A body that is not JSON contributes its text, cut to `limit` characters |
| `Response` | The protocol a response satisfies: `status_code`, `text`, `json()` |

A `body` that is not a dict gives `default` and `None`.

## The envelope

The older envelope was `{"error": <sentence>, "reason": <code>}`. The current
one is `{"error": <kind>, "message": <sentence>, "status": <int>, "reason":
<code>}`, where `error` is a kind such as `bad_request`. A reader that took
`error` as the sentence would show a person `bad_request`; these functions read
both envelopes correctly: the sentence from `message` first, the code from
`reason` only.

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE).
