# student_sim/llm_client.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Dict
import os
import time

from student_sim.config import OPENAI_API_KEY, API_BASE, TEMPERATURE, MAX_TOKENS

@dataclass
class LLMResponse:
    ok: bool
    text: str
    error: Optional[str] = None

class LLMClient:
    def __init__(self, model: str):
        self.model = model
        self.api_key = OPENAI_API_KEY
        self.base_url = API_BASE
        self.max_retries = 100
        self.retry_interval_sec = 2.0

        # 延迟 import，避免环境里没装 openai 直接崩
        self._client = None

    def is_available(self) -> bool:
        # 你这里默认给了一个 key，所以通常恒 True
        return bool(self.api_key) and bool(self.base_url)

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        return self._client

    def chat(
        self,
        system: str,
        user: str,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_TOKENS,
    ) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(ok=False, text="", error="API key or base_url missing")

        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                client = self._get_client()
                resp = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                text = (resp.choices[0].message.content or "").strip()
                if text:
                    return LLMResponse(ok=True, text=text)
                last_error = "empty response text"
            except Exception as e:
                last_error = str(e)

            if attempt < self.max_retries:
                print(
                    f"[LLM retry] model={self.model} attempt={attempt}/{self.max_retries} "
                    f"error={last_error} next_wait={self.retry_interval_sec * attempt:.1f}s",
                    flush=True,
                )
                time.sleep(self.retry_interval_sec * attempt)

        return LLMResponse(ok=False, text="", error=last_error)
