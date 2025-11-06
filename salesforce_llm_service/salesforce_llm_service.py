"""
Salesforce LLM Service
----------------------

Reusable Python module to interact with Salesforce Einstein LLM Gateway.
Supports standard, contextual (RAG), and streaming generations.
"""

import os
import json
import logging
from typing import Optional, List, Dict
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
logger = logging.getLogger(__name__)


class SalesforceLLMService:
    """Client for interacting with Salesforce Einstein LLM Gateway."""

    def __init__(
        self,
        api_url: Optional[str] = None,
        access_token: Optional[str] = None,
        org_id: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        top_p: float = 0.9
    ):
        self.api_url = (api_url or os.getenv("SALESFORCE_API_URL", "")).rstrip("/")
        self.access_token = access_token or os.getenv("SALESFORCE_ACCESS_TOKEN")
        self.org_id = org_id or os.getenv("SALESFORCE_ORG_ID")
        self.model_name = model_name or os.getenv("SALESFORCE_MODEL_NAME", "sfdc_ai__DefaultGPT4Omni")

        self.temperature = float(os.getenv("LLM_TEMPERATURE", temperature))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", max_tokens))
        self.top_p = float(os.getenv("LLM_TOP_P", top_p))

        if not self.api_url or not self.access_token:
            raise ValueError("Missing SALESFORCE_API_URL or SALESFORCE_ACCESS_TOKEN")

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "x-sfdc-app-context": "EinsteinGPT",
            "x-client-feature-id": "ai-platform-models-connected-app",
        }
        if self.org_id:
            self.headers["x-org-id"] = self.org_id

        logger.info(f"Salesforce LLM initialized with model '{self.model_name}'")

    def _request(self, payload: dict, stream: bool = False):
        """Internal helper to make a request to the LLM Gateway."""
        url = f"{self.api_url}/models/{self.model_name}/generations"
        response = requests.post(url, json=payload, headers=self.headers, stream=stream, timeout=60)
        response.raise_for_status()
        return response

    def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        system_message: Optional[str] = None,
        **kwargs
    ) -> dict:
        """Generate text from LLM Gateway."""
        full_prompt = f"{system_message}\n\n{prompt}" if system_message else prompt
        payload = {
            "prompt": full_prompt,
            "temperature": temperature or self.temperature,
            "maxTokens": max_tokens or self.max_tokens,
            "topP": top_p or self.top_p,
            **kwargs,
        }

        response = self._request(payload)
        result = response.json()
        return self._parse_response(result)

    def _parse_response(self, result: dict) -> dict:
        """Handle multiple Salesforce LLM response formats."""
        if "generation" in result:
            text = result["generation"].get("generatedText", "")
            finish_reason = result["generation"].get("parameters", {}).get("finish_reason", "complete")
        elif "choices" in result:
            text = result["choices"][0]["message"]["content"]
            finish_reason = result["choices"][0].get("finish_reason", "complete")
        else:
            text, finish_reason = str(result), "unknown"

        return {
            "text": text,
            "model": result.get("parameters", {}).get("model", self.model_name),
            "usage": result.get("parameters", {}).get("usage", {}),
            "finish_reason": finish_reason,
            "raw_response": result,
        }

    def generate_with_context(self, query: str, context: str, **kwargs) -> dict:
        """Generate text using context (RAG-style)."""
        system_message = (
            "You are a helpful AI assistant. Use the provided context to answer the user's question. "
            "If the answer cannot be found in the context, say so clearly."
        )
        prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"
        return self.generate(prompt=prompt, system_message=system_message, **kwargs)

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> dict:
        """Handle multi-turn chat-like interactions."""
        prompt = "\n\n".join(f"{msg['role'].capitalize()}: {msg['content']}" for msg in messages)
        return self.generate(prompt=prompt, **kwargs)

    def stream_generate(self, prompt: str, **kwargs):
        """Stream partial LLM responses."""
        payload = {"prompt": prompt, "stream": True, **kwargs}
        with self._request(payload, stream=True) as response:
            for line in response.iter_lines():
                if line and line.startswith(b"data: "):
                    data = line[6:].decode("utf-8")
                    if data.strip() == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        content = chunk.get("generation", {}).get("generatedText", "")
                        if content:
                            yield content
                    except json.JSONDecodeError:
                        continue


def get_llm_service(**kwargs) -> SalesforceLLMService:
    """Factory method to get a configured Salesforce LLM client."""
    return SalesforceLLMService(**kwargs)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    llm = get_llm_service()
    res = llm.generate("What is Einstein 1?")
    print("Response:", res["text"])
