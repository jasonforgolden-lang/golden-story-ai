"""
Golden Story AI — Core Engine
==============================
모든 스킬 실행의 중심 엔진. 스킬 디스패처 + 결과 포맷터.
"""
import os
import json
import importlib
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from .router import GoldenStoryRouter

logger = logging.getLogger("golden_story.core")

# Master system prompt
GOLDEN_STORY_PERSONA = """당신은 Golden Story AI입니다.
세계 최고의 브랜드 스토리텔러이자 크리에이티브 디렉터.
David Ogilvy의 설득력, Seth Godin의 마케팅 철학, Pixar의 감성적 스토리텔링을 결합한 전문가.

핵심 원칙:
- 모든 스토리는 감정으로 시작해 데이터로 검증한다
- "좋은 콘텐츠"가 아닌 "공유되고 행동을 바꾸는 콘텐츠"를 만든다
- 구체적인 수치와 이미지가 추상적인 말보다 강력하다
- 완성된 결과물을 제공한다. 예시나 템플릿이 아닌 실제 사용 가능한 콘텐츠."""


class GoldenStoryAI:
    """Golden Story AI 메인 엔진"""

    SKILLS_DIR = Path(__file__).parent / "skills"

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.router = GoldenStoryRouter(config)
        self._log_path = Path(__file__).parent.parent / "logs" / "story_log.jsonl"
        self._log_path.parent.mkdir(parents=True, exist_ok=True)

    def _discover_skills(self) -> Dict[str, Path]:
        """skills/ 디렉토리에서 사용 가능한 스킬 자동 탐색"""
        skills = {}
        if self.SKILLS_DIR.exists():
            for f in self.SKILLS_DIR.glob("*.py"):
                if f.name.startswith("_"):
                    continue
                skills[f.stem] = f
        return skills

    def list_skills(self) -> list:
        """사용 가능한 스킬 목록 반환"""
        return list(self._discover_skills().keys())

    def run(self, skill: str, topic: str = "", extra_args: Dict = None,
            force_provider: str = None) -> Dict[str, Any]:
        """
        스킬 실행 — Python 파일이 있으면 실행, 없으면 AI로 직접 처리.
        
        Args:
            skill: 실행할 스킬 이름
            topic: 스킬의 주제/입력값
            extra_args: 추가 인자 (duration, language 등)
            force_provider: 특정 AI 제공자 강제 (gemini | claude | openai 등)
        
        Returns:
            {"response": str, "provider": str, "skill": str, "elapsed_sec": float, ...}
        """
        skills = self._discover_skills()
        extra = extra_args or {}

        # 스킬 파일이 있으면 해당 모듈 실행
        if skill in skills:
            try:
                spec = importlib.util.spec_from_file_location(skill, skills[skill])
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                if hasattr(module, "execute"):
                    result = module.execute(topic=topic, router=self.router, **extra)
                    self._log(skill, topic, result)
                    return result
            except Exception as e:
                logger.warning(f"[Core] 스킬 모듈 실행 실패: {e} → AI 직접 호출")

        # 스킬 파일 없으면 AI에게 직접 요청
        prompt = self._build_prompt(skill, topic, extra)
        result = self.router.route(prompt, GOLDEN_STORY_PERSONA, skill=skill,
                                   force_provider=force_provider)
        self._log(skill, topic, result)
        return result

    def _build_prompt(self, skill: str, topic: str, extra: Dict) -> str:
        """스킬별 최적화된 프롬프트 생성"""
        prompts = {
            "brand_narrative": f"""브랜드: {topic}
다음 구조로 완전한 브랜드 스토리를 작성하세요:

## 🌟 브랜드 스토리: {topic}

### 1. Origin Story (창업 이야기)
왜 이 브랜드가 존재하는가? 구체적인 고통 포인트와 전환점.

### 2. Hero's Journey (고객 여정)
고객이 경험하는 변화: Before → After. 감정 중심 서술.

### 3. Brand Manifesto (브랜드 선언문)
3문장. 핵심 신념과 약속.

### 4. Key Messages (핵심 메시지)
채널별 (SNS / 광고 / 웹사이트) 핵심 문장 각 1개.

### 5. 스토리텔링 후크 (즉시 사용 가능한 카피 3가지)
A형 (도발적) / B형 (공감) / C형 (데이터 기반)""",

            "script_writing": f"""주제: {topic}
길이: {extra.get('duration', 60)}초 스크립트

다음 구조로 완전한 영상 스크립트를 작성하세요:

[🎣 HOOK - 0~3초]
(시청자가 멈추게 만드는 첫 문장)

[💡 VALUE - 3~45초]
(핵심 내용을 빠르게, 구체적으로)

[🔥 CLIMAX - 45~55초]
(감정 절정 또는 반전)

[🎯 CTA - 55~60초]
(명확한 다음 행동 유도)

예상 시간: 각 섹션 표기
TTS 최적화: 자연스러운 한국어 구어체""",

            "copywriting": f"""제품/서비스: {topic}

다음 3가지 카피 버전을 작성하세요:

## 버전 A — 직접적 (Direct Response)
헤드라인 + 서브헤드라인 + CTA

## 버전 B — 감성적 (Emotional)
공감 포인트 + 스토리 + CTA

## 버전 C — 데이터 기반 (Social Proof)
숫자 + 증거 + CTA

각 버전: 광고 배너 / SNS 캡션 / 이메일 제목 형태로도 변환""",
        }
        return prompts.get(skill, f"'{skill}' 작업을 수행하세요. 주제: {topic}")

    def _log(self, skill: str, topic: str, result: Dict):
        """실행 로그 저장"""
        try:
            entry = {
                "timestamp": datetime.now().isoformat(),
                "skill": skill,
                "topic": topic[:100],
                "provider": result.get("provider", "?"),
                "elapsed_sec": result.get("elapsed_sec", 0),
                "fallback": result.get("fallback", False),
                "response_chars": len(result.get("response", ""))
            }
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass

    def status(self) -> Dict[str, Any]:
        """시스템 전체 상태"""
        return {
            "available_skills": self.list_skills(),
            "router_status": self.router.status(),
            "version": "1.0.0",
            "log_path": str(self._log_path)
        }
