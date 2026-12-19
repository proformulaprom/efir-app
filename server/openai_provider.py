"""OpenAI Responses adapter. Explicit activation required; no automatic retries."""
import json
import urllib.request
import urllib.error
from intelligence import Result, ProviderUnavailable

class OpenAIProvider:
    id = "openai"
    capabilities = frozenset({"text"})
    def __init__(self, api_key, transport=None):
        if not api_key:
            raise ValueError("missing API key")
        self.api_key = api_key
        self.transport = transport or self._send
    def _send(self, payload):
        req = urllib.request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + self.api_key, "Content-Type":"application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError, ValueError):
            raise ProviderUnavailable("OpenAI request failed") from None
    def generate(self, request):
        payload = {"model":request.model, "input":[{"role":m.role,"content":m.text} for m in request.messages],
                   "max_output_tokens":1000, "store":False}
        if request.instructions:
            payload["instructions"] = request.instructions
        data = self.transport(payload)
        if data.get("status") != "completed":
            raise ProviderUnavailable("incomplete response")
        text = "\n".join(part["text"] for item in data.get("output",[]) if item.get("type")=="message"
                         for part in item.get("content",[]) if part.get("type")=="output_text")
        if not text.strip():
            raise ProviderUnavailable("empty response")
        usage = data.get("usage") or {}
        return Result(text,self.id,request.model,usage.get("input_tokens"),usage.get("output_tokens"),None,False)
