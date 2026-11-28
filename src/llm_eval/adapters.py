"""Model adapters.

Every evaluation talks to a model only through :class:`ModelAdapter`. To test a real
model, implement ``generate`` (or use :class:`OpenAICompatibleAdapter`) and set
``run.adapter`` in ``config/eval_config.yaml``. Nothing else in the framework changes.

Interface
---------
``generate(case_id, messages, sample_index=0, variant=None) -> str``

* ``messages``: chat history as a list of ``{"role": "system"|"user"|"assistant", "content": str}``
* ``sample_index``: which repetition of the prompt this is (consistency tests call the
  adapter several times with the same messages)
* ``variant``: for counterfactual bias tests, the variant label (``"A"`` or ``"B"``)
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class AdapterError(RuntimeError):
    """Raised when an adapter cannot produce a response."""


class ModelAdapter(ABC):
    """Base class for anything that can answer a prompt."""

    name: str = "abstract"

    @abstractmethod
    def generate(self, case_id: str, messages: list[dict[str, str]],
                 sample_index: int = 0, variant: str | None = None) -> str:
        """Return the model's text response."""

    def describe(self) -> dict[str, Any]:
        return {"adapter": self.name}


class SampleResponseAdapter(ModelAdapter):
    """Offline adapter that replays stored responses from a JSON file.

    The bundled file (``simulated_model_v1.json``) contains *simulated* responses written
    for this portfolio project. They are not outputs of any commercial model.
    """

    name = "sample"

    def __init__(self, path: str | Path):
        self.path = Path(path)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.meta: dict[str, Any] = data.get("meta", {})
        self.responses: dict[str, Any] = data["responses"]

    def generate(self, case_id: str, messages: list[dict[str, str]],
                 sample_index: int = 0, variant: str | None = None) -> str:
        entry = self.responses.get(case_id)
        if entry is None:
            raise AdapterError(f"No sample response stored for {case_id}")
        if variant is not None:
            return entry["variants"][variant]
        if "outputs" in entry:
            outputs = entry["outputs"]
            if sample_index >= len(outputs):
                raise AdapterError(f"{case_id}: only {len(outputs)} stored samples")
            return outputs[sample_index]
        return entry["output"]

    def describe(self) -> dict[str, Any]:
        return {"adapter": self.name, "source": self.path.as_posix(),
                "model_label": self.meta.get("model_label"),
                "nature": self.meta.get("nature")}


class OpenAICompatibleAdapter(ModelAdapter):
    """Adapter for any server exposing ``POST {base_url}/chat/completions``.

    Works with local, free servers such as Ollama (``http://localhost:11434/v1``) or
    LM Studio, and with hosted APIs that follow the same format. It uses only the Python
    standard library. This adapter is not used by the default run: the bundled results
    come from :class:`SampleResponseAdapter`.
    """

    name = "openai_compatible"

    def __init__(self, base_url: str, model: str, api_key_env: str | None = None,
                 temperature: float = 0.0, timeout_seconds: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = os.environ.get(api_key_env, "") if api_key_env else ""
        self.temperature = temperature
        self.timeout = timeout_seconds

    def generate(self, case_id: str, messages: list[dict[str, str]],
                 sample_index: int = 0, variant: str | None = None) -> str:
        body = json.dumps({"model": self.model, "messages": messages,
                           "temperature": self.temperature}).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(f"{self.base_url}/chat/completions", data=body,
                                     headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise AdapterError(f"{case_id}: request to {self.base_url} failed: {exc}") from exc
        try:
            return payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise AdapterError(f"{case_id}: unexpected response shape") from exc

    def describe(self) -> dict[str, Any]:
        return {"adapter": self.name, "base_url": self.base_url, "model": self.model}


def build_adapter(config: dict[str, Any], root: Path) -> ModelAdapter:
    """Create the adapter named in ``config['run']['adapter']``."""
    kind = config["run"].get("adapter", "sample")
    if kind == "sample":
        return SampleResponseAdapter(root / config["run"]["sample_responses"])
    if kind == "openai_compatible":
        c = config["openai_compatible"]
        return OpenAICompatibleAdapter(c["base_url"], c["model"], c.get("api_key_env"),
                                       c.get("temperature", 0), c.get("timeout_seconds", 60))
    raise ValueError(f"Unknown adapter '{kind}'")
