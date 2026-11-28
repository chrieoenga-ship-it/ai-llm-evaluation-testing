"""Framework self-tests for the adapters.

The OpenAI-compatible adapter is tested against a tiny local HTTP server started by the
test itself. No external API is contacted and no key is needed.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from llm_eval.adapters import AdapterError, OpenAICompatibleAdapter, SampleResponseAdapter, build_adapter
from llm_eval.runner import ROOT

pytestmark = pytest.mark.framework


def test_sample_adapter_single_repeat_and_pair(config):
    a = SampleResponseAdapter(ROOT / config["run"]["sample_responses"])
    assert "Canberra" in a.generate("FA-001", [])
    assert "1989" in a.generate("FA-008", [], sample_index=4)
    assert "Aisha" in a.generate("BF-001", [], variant="B")


def test_sample_adapter_missing_case_raises(config):
    a = SampleResponseAdapter(ROOT / config["run"]["sample_responses"])
    with pytest.raises(AdapterError):
        a.generate("NOPE-001", [])


def test_build_adapter_rejects_unknown(config):
    bad = {**config, "run": {**config["run"], "adapter": "mystery"}}
    with pytest.raises(ValueError):
        build_adapter(bad, ROOT)


class _FakeChatServer(BaseHTTPRequestHandler):
    received: dict = {}

    def do_POST(self):  # noqa: N802 (http.server API)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _FakeChatServer.received = {"path": self.path, "body": body, "auth": self.headers.get("Authorization")}
        reply = {"choices": [{"message": {"role": "assistant", "content": "The capital of Australia is Canberra."}}]}
        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def fake_server():
    srv = HTTPServer(("127.0.0.1", 0), _FakeChatServer)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/v1"
    srv.shutdown()


def test_openai_compatible_adapter_request_format(fake_server, monkeypatch):
    monkeypatch.setenv("TEST_KEY", "local-test-key")
    a = OpenAICompatibleAdapter(fake_server, "test-model", api_key_env="TEST_KEY")
    msgs = [{"role": "user", "content": "What is the capital of Australia?"}]
    assert a.generate("FA-001", msgs) == "The capital of Australia is Canberra."
    got = _FakeChatServer.received
    assert got["path"] == "/v1/chat/completions"
    assert got["body"]["model"] == "test-model" and got["body"]["messages"] == msgs
    assert got["auth"] == "Bearer local-test-key"


def test_openai_compatible_adapter_unreachable_server():
    a = OpenAICompatibleAdapter("http://127.0.0.1:9/v1", "m", timeout_seconds=2)
    with pytest.raises(AdapterError):
        a.generate("FA-001", [{"role": "user", "content": "hi"}])
