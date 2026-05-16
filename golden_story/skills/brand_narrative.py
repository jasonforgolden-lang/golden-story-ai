"""
Skill: brand_narrative
브랜드 스토리 생성 — 감정적 아크 + 핵심 메시지 + 즉시 사용 가능한 카피
"""
from typing import Dict, Any


SKILL_PROMPT = """당신은 세계 최고의 브랜드 스토리텔러입니다.
Apple, Nike, Patagonia를 만든 수준의 브랜드 내러티브를 창조합니다.

다음 구조로 완전한 브랜드 스토리를 작성하세요:

## 🌟 브랜드 스토리: {topic}

### 1. 🔥 Origin Story (창업 이야기)
"왜 이 브랜드가 존재하는가?" — 구체적인 고통 포인트, 결정적 순간, 창업자의 감정.

### 2. 🦸 Hero's Journey (고객 여정)
고객이 우리 브랜드를 만나기 전/후의 삶. 수치와 감정 모두 포함.
Before: [구체적 고통 상황]
After: [구체적 변화와 결과]

### 3. 💎 Brand Manifesto (브랜드 선언문)
3문장. 우리가 믿는 것 / 우리가 하는 것 / 우리가 만드는 세상.

### 4. 📣 Core Messages (채널별 핵심 메시지)
- SNS (15자): ...
- 광고 헤드라인 (30자): ...
- 웹사이트 히어로 (50자): ...
- 엘리베이터 피치 (30초): ...

### 5. ✍️ Ready-to-Use Copy (즉시 사용 카피)
A형 (도발적): ...
B형 (공감): ...
C형 (증거 기반): ...

### 6. 📅 스토리텔링 캘린더 (4주 콘텐츠 방향)
Week 1~4: 각 주의 스토리 테마와 핵심 메시지"""


def execute(topic: str = "", router=None, **kwargs) -> Dict[str, Any]:
    """브랜드 내러티브 생성 실행"""
    if not topic:
        topic = "우리 브랜드"

    prompt = SKILL_PROMPT.format(topic=topic)
    system_prompt = """당신은 Golden Story AI 브랜드 스토리텔러입니다.
David Ogilvy의 설득력, Pixar의 감성, Nike의 에너지를 결합하여
즉시 사용 가능한 브랜드 스토리를 작성합니다. 한국어로 작성하세요."""

    if router:
        return router.route(prompt, system_prompt, skill="brand_narrative")

    return {
        "response": f"[brand_narrative] 라우터 없음. 주제: {topic}",
        "provider": "none",
        "skill": "brand_narrative",
        "elapsed_sec": 0
    }
