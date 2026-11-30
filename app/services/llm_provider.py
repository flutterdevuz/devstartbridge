import os
import json
import logging
import re
import hashlib
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Set
import requests

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    @abstractmethod
    def generate_analysis(
        self,
        system_instruction: str,
        user_context: str,
        expected_numbers: Set[str],
        temperature: float = 0.1,
        max_retries: int = 2
    ) -> Optional[Dict[str, Any]]:
        pass


class OllamaProvider(BaseLLMProvider):
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 15
    ):
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
        self.timeout = timeout
        self._cache: Dict[str, Dict[str, Any]] = {}

    def is_available(self) -> bool:
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return res.status_code == 200
        except Exception:
            return False

    def _extract_numbers(self, text: str) -> Set[str]:
        raw = re.findall(r'\b\d+(?:\.\d+)?%?\b', text)
        cleaned = set()
        for r in raw:
            c = r.rstrip('%')
            cleaned.add(c)
            try:
                f = float(c)
                if f.is_integer():
                    cleaned.add(str(int(f)))
                else:
                    cleaned.add(str(f))
            except ValueError:
                pass
        return cleaned

    def validate_guard(self, ai_data: Dict[str, Any], allowed_numbers: Set[str]) -> bool:
        """
        Hallucination Guard:
        AI javobidagi raqamlar yuborilgan statistikada mavjud bo'lishi shart.
        Faqat ruxsat berilgan sonlar (yoki 1..4 gacha tartib raqamlari) qabul qilinadi.
        """
        combined_text = " ".join([
            str(ai_data.get("summary", "")),
            " ".join(ai_data.get("strengths", [])),
            " ".join(ai_data.get("weaknesses", [])),
            " ".join(ai_data.get("recommendations", []))
        ])

        found_numbers = self._extract_numbers(combined_text)
        # 1, 2, 3, 4, 5 tartib raqamlariga (punktlarga) ruxsat beriladi
        permitted = set(allowed_numbers)
        permitted.update({"1", "2", "3", "4", "5", "10", "100"})

        for num in found_numbers:
            if num not in permitted:
                logger.warning(f"Hallucination guard rejected number: '{num}' not in permitted: {permitted}")
                return False
        return True

    def generate_analysis(
        self,
        system_instruction: str,
        user_context: str,
        expected_numbers: Set[str],
        temperature: float = 0.1,
        max_retries: int = 2
    ) -> Optional[Dict[str, Any]]:
        # Hash kesh kaliti
        cache_key = hashlib.sha256(f"{system_instruction}::{user_context}".encode()).hexdigest()
        if cache_key in self._cache:
            return self._cache[cache_key]

        if not self.is_available():
            logger.info("Ollama is not running locally; skipping external LLM call.")
            return None

        prompt = (
            f"{system_instruction}\n\n"
            f"Foydalanuvchi ma'lumotlari va statistikasi:\n{user_context}\n\n"
            "JAVOBINGIZNI FAQAT QUYIDAGI JSON FORMATIDA QAYTARING:\n"
            "{\n"
            '  "summary": "Qisqa xulosa",\n'
            '  "strengths": ["Kuchli tomon 1", "Kuchli tomon 2"],\n'
            '  "weaknesses": ["Zaif tomon 1", "Zaif tomon 2"],\n'
            '  "recommendations": ["Tavsiya 1", "Tavsiya 2"],\n'
            '  "basis": "Tahlil asoslangan ma\'lumotlar tavsifi"\n'
            "}"
        )

        for attempt in range(max_retries + 1):
            try:
                res = requests.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json",
                        "options": {
                            "temperature": temperature
                        }
                    },
                    timeout=self.timeout
                )
                if res.status_code == 200:
                    raw_text = res.json().get("response", "{}")
                    data = json.loads(raw_text)
                    if isinstance(data, dict) and "summary" in data:
                        # Guard tekshiruvi
                        if self.validate_guard(data, expected_numbers):
                            self._cache[cache_key] = data
                            return data
                        else:
                            logger.info(f"Guard failed on attempt {attempt + 1}, retrying...")
                            prompt += "\nDIQQAT: Matnga berilgan statistikada yo'q yangi raqamlarni qo'shmang!"
            except Exception as e:
                logger.warning(f"Ollama call attempt {attempt + 1} failed: {e}")

        return None


# Global instansiya
default_llm_provider = OllamaProvider()
