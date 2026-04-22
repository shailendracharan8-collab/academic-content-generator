from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass

from generator import generate_paper
from prompts import ACADEMIC_INSTRUCTIONS, build_user_prompt


class GenerationError(RuntimeError):
    pass


@dataclass
class GenerationRequest:
    topic: str
    provider: str = "offline"
    model: str | None = None


class OfflineGeneratorProvider:
    name = "offline"

    def generate(self, request: GenerationRequest) -> str:
        return generate_paper(request.topic)


class OpenAIResponsesProvider:
    name = "openai"
    api_url = "https://api.openai.com/v1/responses"

    def generate(self, request: GenerationRequest) -> str:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise GenerationError(
                "OPENAI_API_KEY is not set. Add your API key to use the OpenAI provider."
            )

        model = (request.model or os.getenv("OPENAI_MODEL") or "gpt-5.2").strip()
        payload = {
            "model": model,
            "instructions": ACADEMIC_INSTRUCTIONS,
            "input": build_user_prompt(request.topic),
            "text": {"format": {"type": "text"}},
        }

        http_request = urllib.request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(http_request, timeout=90) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise GenerationError(
                f"OpenAI request failed with HTTP {exc.code}: {body}"
            ) from exc
        except urllib.error.URLError as exc:
            raise GenerationError(
                "Unable to reach the OpenAI API. Check your network access and API key."
            ) from exc

        data = json.loads(body)
        output_text = self._extract_text(data)
        if not output_text.strip():
            raise GenerationError("OpenAI returned an empty response.")
        return output_text.strip()

    def _extract_text(self, data: dict) -> str:
        collected: list[str] = []
        for item in data.get("output", []):
            if item.get("type") != "message":
                continue
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    collected.append(content.get("text", ""))
        return "\n".join(part for part in collected if part)


def get_provider(provider_name: str):
    normalized = provider_name.strip().lower()
    if normalized == "offline":
        return OfflineGeneratorProvider()
    if normalized == "openai":
        return OpenAIResponsesProvider()
    raise GenerationError(f"Unsupported provider: {provider_name}")


def generate_content(topic: str, provider_name: str = "offline", model: str | None = None) -> str:
    request = GenerationRequest(topic=topic, provider=provider_name, model=model)
    provider = get_provider(request.provider)
    return provider.generate(request)
