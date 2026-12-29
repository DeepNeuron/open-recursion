"""End-to-end checks through localhost or an authenticated Cloud Run proxy."""
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main(port):
    base = f"http://127.0.0.1:{int(port)}"
    data = (Path(__file__).parent / "rates.json").read_bytes()

    def post(path, body, status=200, mime="application/json"):
        req = Request(base + path, data=body, headers={"Content-Type": mime})
        try:
            with urlopen(req, timeout=15) as r:
                assert status == r.status
                return json.load(r)
        except HTTPError as exc:
            assert exc.code == status, exc.code
            assert "errorMessage" in json.load(exc)

    with urlopen(base + "/healthz", timeout=15) as r:
        assert json.load(r)["status"] == "ok"
    rows = json.loads(data)
    out = post("/v1/rates", data)
    assert [r["arithmetic"] for r in out] == ["mismatch", "mismatch", "unresolved", "match"]
    assert out[1]["bounds"] == ["12", "12"]
    assert out[2]["required_unknown_successes"] == 10
    calls = [[json.dumps(row)] for row in rows] + [[None], [json.dumps(rows[0])]]
    request = json.dumps({"requestId": "test", "calls": calls}).encode()
    answers = post("/bigquery-v1", request)["replies"]
    assert [json.loads(a) if a is not None else None for a in answers] == out + [None, out[0]]
    assert post("/bigquery-v1", request)["replies"] == answers
    post("/v1/rates", b"[]", 400)
    post("/v1/rates", json.dumps(rows * 2).encode(), 400)
    post("/v1/rates", data.replace(b'"units"', b'"units", "id": "other"'), 400)
    post("/v1/rates", data, 415, "text/plain")
    post("/v1/rates", b" " * 262145, 413)
    post("/bigquery-v1", b'{"calls":[["{}"]]}', 400)
    post("/bigquery-v1", json.dumps({"calls": [[None]] * 51}).encode(), 400)
    print("PASS: health, four claim cases, ordered BigQuery replies, retry, invalid inputs")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else 8080)
