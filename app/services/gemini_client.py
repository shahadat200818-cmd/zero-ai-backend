"""
Gemini client — AI উত্তর generate করে।
503 error হলে automatic retry + fallback model।
"""
import time
from google import genai
from google.genai import types
from typing import Optional
from app.config import settings


class GeminiService:
    """Gemini API wrapper with retry + fallback।"""

    _instance = None
    _client = None
    _active_model = None

    def __new__(cls):
        # Singleton
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """Gemini client initialize করো (startup-এ একবার)।"""
        if self._client is None:
            print("🔧 Initializing Gemini client...")
            self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

            # কাজ করে এমন model খুঁজে বের করো
            self._find_working_model()

        return self._client

    def _find_working_model(self):
        """কাজ করে এমন model খুঁজে বের করো।"""
        config = types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=20,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )

        for model_name in settings.GEMINI_MODELS:
            try:
                self._client.models.generate_content(
                    model=model_name,
                    contents="Hi",
                    config=config,
                )
                self._active_model = model_name
                print(f"✅ Active Gemini model: {model_name}")
                return
            except Exception:
                continue

        raise RuntimeError("❌ কোনো Gemini model কাজ করছে না")

    def generate(
        self,
        prompt: str,
        max_retries: int = 2,
    ) -> Optional[str]:
        """উত্তর generate করো, error হলে fallback model ব্যবহার করো।"""
        if self._client is None:
            self.connect()

        config = types.GenerateContentConfig(
            temperature=settings.DEFAULT_TEMPERATURE,
            max_output_tokens=settings.MAX_OUTPUT_TOKENS,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )

        # Active model দিয়ে আগে চেষ্টা করো, তারপর বাকিগুলো
        models_to_try = [self._active_model] + [
            m for m in settings.GEMINI_MODELS if m != self._active_model
        ]

        for model_name in models_to_try:
            if not model_name:
                continue

            for attempt in range(max_retries):
                try:
                    response = self._client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=config,
                    )

                    # Response থেকে text বের করো
                    if hasattr(response, "text") and response.text:
                        self._active_model = model_name
                        return response.text
                    elif response.candidates:
                        parts = response.candidates[0].content.parts
                        text = "".join(
                            p.text for p in parts
                            if hasattr(p, "text") and p.text
                        )
                        if text:
                            self._active_model = model_name
                            return text

                except Exception as e:
                    err = str(e).lower()

                    # 503 error — server busy
                    if ("503" in err or "unavailable" in err) and attempt < max_retries - 1:
                        time.sleep(3)
                        continue

                    # 429 error — rate limit
                    elif ("429" in err or "quota" in err) and attempt < max_retries - 1:
                        time.sleep(10)
                        continue

                    # অন্য error — পরের model-এ যাও
                    else:
                        break

        return None

    @property
    def active_model(self) -> str:
        """কোন model active আছে।"""
        return self._active_model or "unknown"


# Singleton instance
gemini_service = GeminiService()