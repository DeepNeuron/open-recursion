"""Stateless Cloud Run adapter. IAM is enforced by the hosting service."""
import json
from http import HTTPStatus

import check_rates

MAX_BYTES = 256 * 1024
MAX_CALLS = 50


def bigquery(payload):
    """Each call holds one STRING with a JSON record. Return one STRING per row."""
    calls = payload.get("calls") if isinstance(payload, dict) else None
    if not isinstance(calls, list) or not 1 <= len(calls) <= MAX_CALLS:
        raise ValueError("invalid batch")
    replies = []
    for args in calls:
        if not isinstance(args, list) or len(args) != 1:
            raise ValueError("invalid argument count")
        if args[0] is None:
            replies.append(None)
            continue
        if not isinstance(args[0], str):
            raise ValueError("expected string")
        # Calls represent distinct SQL rows. Repeated IDs across calls are OK.
        row = json.loads(args[0], object_pairs_hook=check_rates.unique_keys)
        replies.append(json.dumps(check_rates.check(row)))
    return {"replies": replies}


def app(environ, start_response):
    def respond(status, obj, extra=()):
        body = json.dumps(obj).encode()
        headers = [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                   ("Content-Length", str(len(body))), *extra]
        start_response(f"{status} {HTTPStatus(status).phrase}", headers)
        return [body]

    path = environ["PATH_INFO"]
    method = environ["REQUEST_METHOD"]
    if path == "/healthz" and method == "GET":
        return respond(200, {"status": "ok"})
    if path not in ("/v1/rates", "/bigquery-v1"):
        return respond(404, {"errorMessage": "Unknown route"})
    if method != "POST":
        return respond(405, {"errorMessage": "Use POST"}, [("Allow", "POST")])
    if environ.get("CONTENT_TYPE", "").split(";")[0].strip().lower() != "application/json":
        return respond(415, {"errorMessage": "Send application/json"})
    try:
        length = environ.get("CONTENT_LENGTH")
        if length and int(length) > MAX_BYTES:
            return respond(413, {"errorMessage": "Batch exceeds 256 KiB"})
        if not length and not environ.get("wsgi.input_terminated"):
            return respond(411, {"errorMessage": "Content length required"})
        if length and int(length) <= 0:
            raise ValueError("empty body")
        data = environ["wsgi.input"].read(int(length) if length else MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            return respond(413, {"errorMessage": "Batch exceeds 256 KiB"})
        if length and len(data) != int(length):
            raise ValueError("short body")
        raw = data.decode("utf-8")
        if path == "/v1/rates":
            return respond(200, check_rates.audit(raw))
        return respond(200, bigquery(json.loads(raw, object_pairs_hook=check_rates.unique_keys)))
    except (ValueError, RecursionError):
        # Never echo input fields or parser diagnostics to clients or logs.
        return respond(400, {"errorMessage": "Invalid claim-audit input or batch"})
