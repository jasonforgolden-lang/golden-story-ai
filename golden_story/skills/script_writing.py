"""
Skill: script_writing
YouTube / Reels / 광고 영상 스크립트 생성
"""
from typing import Dict, Any


def execute(topic: str = "", router=None, duration: int = 60, **kwargs) -> Dict[str, Any]:
    """영상 스크립트 생성"""
    if not topic:
        topic = "우리 제품/서비스"

    prompt = f"""주제: {topic}
목표 길이: {duration}초

다음 구조로 완전한 영상 스크립트를 작성하세요:

[🎣 HOOK — 0~3초] ← 반드시 질문 또는 충격 발언
(스크립트)

[💡 PROBLEM — 3~15초]
(공감 가능한 문제 상황 묘사)

[✨ SOLUTION — 15~{duration-15}초]
(해결책 제시 + 증거)

[🔥 PROOF — {duration-15}~{duration-5}초]
(숫자 또는 후기)

[🎯 CTA — {duration-5}~{duration}초]
(구체적 다음 행동)

---
📊 예상 시간: 각 섹션 표기
💬 TTS 최적화 버전 (자연스러운 구어체)
📱 자막 최적화 (짧은 문장 + 핵심 키워드 강조)"""

    system_prompt = """당신은 Golden Story AI 스크립트 작가입니다.
MrBeast, 고동완, 슈카월드 수준의 후킹력을 가진 스크립트를 작성합니다.
첫 3초에 시청자를 사로잡는 것이 최우선입니다. 한국어로 작성하세요."""

    if router:
        return router.route(prompt, system_prompt, skill="script_writing")

    return {"response": f"[script_writing] 라우터 없음", "provider": "none", "skill": "script_writing", "elapsed_sec": 0}
