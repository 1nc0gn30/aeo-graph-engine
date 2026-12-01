"""Unit tests for POST /api/claims/analyze (Claim Matrix Studio endpoint)."""

import json
import threading
import urllib.error
import urllib.request

from aeo_graph_engine.ui_server import start_ui_server

SAMPLE = (
    "Our engine processes 50000 events per second with 99.9 percent uptime. "
    "The distributed architecture isolates tenant workloads across availability zones. "
    " placebo text without assertions fills the remaining space for the analyzer input."
)


def _serve():
    server = start_ui_server(host="127.0.0.1", port=0)
    host, port = server.server_address
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, f"http://{host}:{port}"


def _post(base, payload):
    req = urllib.request.Request(
        base + "/api/claims/analyze",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def test_claims_analyze_happy_path():
    server, base = _serve()
    try:
        status, data = _post(base, {"content": SAMPLE, "title": "Demo Doc"})
        assert status == 200
        assert data["matrix"]["total_claims"] >= 1
        assert data["matrix"]["url_or_title"] == "Demo Doc"
        assert isinstance(data["svg"], str) and "<svg" in data["svg"]
        assert isinstance(data["markdown"], str) and "Claim" in data["markdown"]
        assert sum(data["matrix"]["category_counts"].values()) == data["matrix"]["total_claims"]
    finally:
        server.shutdown()


def test_claims_analyze_rejects_empty_content():
    server, base = _serve()
    try:
        for bad in ({}, {"content": ""}, {"content": "   "}, {"content": 42}):
            req = urllib.request.Request(
                base + "/api/claims/analyze",
                data=json.dumps(bad).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            try:
                with urllib.request.urlopen(req):
                    raise AssertionError("expected HTTP 400 for %r" % (bad,))
            except urllib.error.HTTPError as exc:
                assert exc.code == 400
                body = json.loads(exc.read().decode("utf-8"))
                assert "error" in body
    finally:
        server.shutdown()


def test_claims_analyze_caps_oversize_content():
    server, base = _serve()
    try:
        req = urllib.request.Request(
            base + "/api/claims/analyze",
            data=json.dumps({"content": "word " * 50000}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req):
                raise AssertionError("expected HTTP 400 for oversize content")
        except urllib.error.HTTPError as exc:
            assert exc.code == 400
    finally:
        server.shutdown()
