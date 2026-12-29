import json
from typing import Any

import httpx

from app.core.config import get_settings
from app.services.ai.prompts import ANALYSIS_PROMPT, CHAT_PROMPT, SYSTEM_GUARDRAILS


class AIProviderError(Exception):
    pass


class AIProvider:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def live(self) -> bool:
        return self.settings.live_ai_enabled

    def analyze_document(self, pages: list[dict], language: str) -> dict[str, Any] | None:
        if not self.live:
            return None
        page_text = "\n\n".join(
            f"[Page {page['page_number']}]\n{page['text']}" for page in pages
        )
        prompt = ANALYSIS_PROMPT.format(language=_language_name(language), pages=page_text[:20000])
        content = self._chat(prompt)
        return _parse_json(content)

    def answer_question(
        self,
        question: str,
        evidence: list[dict],
        profile: dict[str, Any],
        language: str,
    ) -> str | None:
        if not self.live:
            return None
        evidence_text = "\n\n".join(
            f"[Page {item['page_number']}] {item['text']}" for item in evidence
        ) or "No retrieved evidence."
        prompt = CHAT_PROMPT.format(
            language=_language_name(language),
            profile=json.dumps(profile, ensure_ascii=False),
            evidence=evidence_text,
            question=question,
        )
        return self._chat(prompt)

    def _chat(self, user_prompt: str) -> str:
        url = self.settings.openai_base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.settings.openai_model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": SYSTEM_GUARDRAILS},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=self.settings.ai_timeout_seconds) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except Exception as exc:
            raise AIProviderError("The AI provider request failed") from exc


def _language_name(code: str) -> str:
    return "Burmese" if code == "my" else "English"


def _parse_json(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError as exc:
        raise AIProviderError("The AI provider returned invalid JSON") from exc
    raise AIProviderError("The AI provider returned an unexpected payload")
