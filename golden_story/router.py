"""
Golden Story AI — Multi-AI Routing Engine
=========================================
에이전트별 최적 AI 제공자를 자동 선택하고 폴백 체인을 관리합니다.
"""
import os
import json
import time
import threading
import logging
from typing import Optional, Dict, Any, List
from pathlib import Path

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

logger = logging.getLogger("golden_story.router")

# ─── 모델 카탈로그 ────────────────────────────────────────────────
MODEL_CATALOG = {
    "gemini": {
        "recommended": "gemini-2.5-flash-preview-05-20",
        "flagship":    "gemini-2.5-pro-preview-05-06",
        "endpoint":    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "key_env":     ["GEMINI_API_KEY", "GEMINI_API_KEYS"],
    },
    "claude": {
        "recommended": "claude-sonnet-4-5",
        "flagship":    "claude-opus-4-5",
        "endpoint":    "https://api.anthropic.com/v1/messages",
        "key_env":     ["ANTHROPIC_API_KEY"],
    },
    "openai": {
        "recommended": "gpt-4o-mini",
        "flagship":    "gpt-4o",
        "endpoint":    "https://api.openai.com/v1/chat/completions",
        "key_env":     ["OPENAI_API_KEY"],
    },
    "groq": {
        "recommended": "llama-3.3-70b-versatile",
        "flagship":    "llama-3.3-70b-versatile",
        "endpoint":    "https://api.groq.com/openai/v1/chat/completions",
        "key_env":     ["GROQ_API_KEY"],
    },
    "openrouter": {
        "recommended": "deepseek/deepseek-chat",
        "flagship":    "deepseek/deepseek-r1",
        "endpoint":    "https://openrouter.ai/api/v1/chat/completions",
        "key_env":     ["OPENROUTER_API_KEY"],
    },
}

# ─── 스킬별 제공자 선호도 ────────────────────────────────────────
SKILL_PROVIDER_MAP = {
    "brand_narrative": "gemini",
    "script_writing":  "gemini",
    "copywriting":     "claude",
    "check_system":    "groq",
    "update_system":   "gemini",
    "fact_checking":   "openrouter",
    "seo_blog":        "claude",
    "ad_copy":         "claude",
    "default":         "gemini",
}


class GoldenStoryRouter:
    """Golden Story AI 전용 멀티-AI 라우터"""

    def __init__(self, config: Dict[str, Any] = None):
        self._config = config or {}
        self._keys: Dict[str, List[str]] = {}
        self._key_index: Dict[str, int] = {}
        self._blocked: Dict[str, float] = {}
        self._lock = threading.Lock()
        self._load_keys()

    def _load_keys(self):
        """환경변수 + .env 파일에서 API 키 로드"""
        try:
            from dotenv import load_dotenv
            env_path = Path(__file__).parent.parent / ".env"
            if env_path.exists():
                load_dotenv(env_path)
        except ImportError:
            pass

        for provider, info in MODEL_CATALOG.items():
            keys = []
            for env_name in info["key_env"]:
                val = os.environ.get(env_name, "")
                if val:
                    # 쉼표 구분 멀티키 지원
                    if "," in val:
                        keys.extend([k.strip() for k in val.split(",") if k.strip()])
                    else:
                        keys.append(val.strip())
            self._keys[provider] = keys
            self._key_index[provider] = 0

    def _get_key(self, provider: str) -> Optional[str]:
        """라운드-로빈으로 사용 가능한 키 반환"""
        with self._lock:
            keys = self._keys.get(provider, [])
            if not keys:
                return None
            now = time.time()
            for _ in range(len(keys)):
                idx = self._key_index[provider] % len(keys)
                self._key_index[provider] += 1
                key = keys[idx]
                if self._blocked.get(key, 0) <= now:
                    return key
            return None

    def _block_key(self, key: str, seconds: int = 60):
        with self._lock:
            self._blocked[key] = time.time() + seconds
            logger.warning(f"[Router] 키 차단 {seconds}초: ...{key[-6:]}")

    def _call_gemini(self, prompt: str, system_prompt: str, model: str) -> str:
        key = self._get_key("gemini")
        if not key:
            raise RuntimeError("Gemini API 키 없음")
        url = MODEL_CATALOG["gemini"]["endpoint"].format(model=model)
        body = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.75, "maxOutputTokens": 4096}
        }
        resp = requests.post(url, headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                             json=body, timeout=60)
        if resp.status_code == 429:
            self._block_key(key, 60)
            raise RuntimeError("Gemini 429 할당량 초과")
        if resp.status_code in (401, 403):
            self._block_key(key, 3600)
            raise RuntimeError(f"Gemini {resp.status_code} 인증 오류")
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]

    def _call_claude(self, prompt: str, system_prompt: str, model: str) -> str:
        key = self._get_key("claude")
        if not key:
            raise RuntimeError("Anthropic API 키 없음")
        resp = requests.post(
            MODEL_CATALOG["claude"]["endpoint"],
            headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": model, "max_tokens": 4096, "system": system_prompt,
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()["content"][0]["text"]

    def _call_openai_compatible(self, provider: str, prompt: str, system_prompt: str, model: str) -> str:
        key = self._get_key(provider)
        if not key:
            raise RuntimeError(f"{provider} API 키 없음")
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        if provider == "openrouter":
            headers["HTTP-Referer"] = "https://github.com/YOUR_USERNAME/golden-story-ai"
        resp = requests.post(
            MODEL_CATALOG[provider]["endpoint"],
            headers=headers,
            json={"model": model, "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ], "temperature": 0.75},
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    def route(self, prompt: str, system_prompt: str, skill: str = "default",
              force_provider: Optional[str] = None) -> Dict[str, Any]:
        """
        최적 제공자로 라우팅. 실패 시 자동 폴백.
        Returns: {"response": str, "provider": str, "model": str, "elapsed_sec": float, "fallback": bool}
        """
        preferred = force_provider or SKILL_PROVIDER_MAP.get(skill, SKILL_PROVIDER_MAP["default"])
        default_lang = os.environ.get("DEFAULT_LANGUAGE", "ko")
        if default_lang == "ko" and "한국어" not in system_prompt:
            system_prompt += " 한국어로 답변하세요."

        # 폴백 체인 구성
        chain = [preferred]
        for p in ["gemini", "claude", "openai", "groq", "openrouter"]:
            if p not in chain:
                chain.append(p)

        errors = {}
        for provider in chain:
            if not self._keys.get(provider):
                continue
            try:
                start = time.time()
                model = MODEL_CATALOG[provider]["recommended"]
                if provider == "gemini":
                    text = self._call_gemini(prompt, system_prompt, model)
                elif provider == "claude":
                    text = self._call_claude(prompt, system_prompt, model)
                else:
                    text = self._call_openai_compatible(provider, prompt, system_prompt, model)
                elapsed = round(time.time() - start, 2)
                return {
                    "response": text,
                    "provider": provider,
                    "model": model,
                    "elapsed_sec": elapsed,
                    "fallback": provider != preferred,
                    "skill": skill
                }
            except Exception as e:
                errors[provider] = str(e)
                logger.warning(f"[Router] {provider} 실패: {e}")
                continue

        error_msg = " | ".join([f"{p}: {e}" for p, e in errors.items()])
        raise RuntimeError(f"모든 AI 제공자 실패:\n{error_msg}")

    def status(self) -> Dict[str, Any]:
        """현재 라우터 상태"""
        now = time.time()
        result = {}
        for provider, keys in self._keys.items():
            available = [k for k in keys if self._blocked.get(k, 0) <= now]
            result[provider] = {
                "configured": len(keys) > 0,
                "available_keys": len(available),
                "total_keys": len(keys)
            }
        return result
