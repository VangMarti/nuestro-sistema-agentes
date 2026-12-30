"""
Cliente de modelo de lenguaje.
Soporta cualquier API compatible con OpenAI (OpenAI, xAI/Grok, Groq, OpenRouter, etc.)
Incluye reintentos automáticos para errores 429 (rate limit).
"""

import requests
import os
import time
from typing import Optional


class LLMError(Exception):
    """El modelo no ha podido dar una respuesta válida."""


class LLMClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.x.ai/v1",
        model: str = "grok-3",
        temperature: float = 0.2,
        max_retries: int = 3
    ):
        self.api_key = api_key or os.getenv("XAI_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.max_retries = max_retries

        if not self.api_key:
            raise ValueError(
                "No se encontró API key.\n"
                "Ponla como variable de entorno o pásala al crear el cliente."
            )

    def chat(self, prompt: str, system: Optional[str] = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "stream": False
        }

        last_error = None
        for attempt in range(1, self.max_retries + 1):
            wait = 5 * attempt
            try:
                response = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers, json=payload, timeout=60
                )
                if response.status_code == 429 or response.status_code >= 500:
                    last_error = f"HTTP {response.status_code}"
                    try:
                        wait = float(response.headers.get("retry-after", 8 * attempt))
                    except ValueError:
                        wait = 8 * attempt
                    if wait > 120:
                        raise LLMError(f"Cuota agotada: reintentar en {wait:.0f}s")
                elif response.status_code >= 400:
                    raise LLMError(f"HTTP {response.status_code}: {response.text[:200]}")
                else:
                    content = response.json()["choices"][0]["message"]["content"]
                    if not content:
                        raise LLMError("El modelo devolvió una respuesta vacía")
                    return content
            except requests.exceptions.RequestException as e:
                last_error = str(e)
            except (ValueError, KeyError, IndexError, TypeError) as e:
                raise LLMError(f"Respuesta del modelo no válida: {e}")

            if attempt < self.max_retries:
                print(f"   ⏳ {last_error}. Reintento en {wait:.0f}s...")
                time.sleep(wait)

        raise LLMError(f"Fallo tras {self.max_retries} intentos: {last_error}")


def create_grok_client(api_key: Optional[str] = None) -> LLMClient:
    return LLMClient(
        api_key=api_key,
        base_url="https://api.x.ai/v1",
        model="grok-3"
    )


def create_openai_client(api_key: Optional[str] = None) -> LLMClient:
    return LLMClient(
        api_key=api_key,
        base_url="https://api.openai.com/v1",
        model="gpt-4o-mini"
    )


def create_groq_client(api_key: Optional[str] = None) -> LLMClient:
    """Cliente listo para Groq (free tier)"""
    return LLMClient(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        model="openai/gpt-oss-20b",
        max_retries=4
    )
