"""
examples/basic_story.py — Golden Story AI 기본 사용 예시
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from golden_story import GoldenStoryAI

def main():
    print("🌟 Golden Story AI — 기본 예시\n")

    ai = GoldenStoryAI()

    # ── 예시 1: 브랜드 스토리 생성 ──────────────────────────────
    print("=" * 55)
    print("예시 1: 브랜드 내러티브")
    print("=" * 55)
    result = ai.run(
        skill="brand_narrative",
        topic="AI 기반 건강 관리 앱 — 직장인의 번아웃을 예방한다"
    )
    print(result["response"][:1000] + "...\n")
    print(f"[제공자: {result['provider']} | {result['elapsed_sec']}초]\n")

    # ── 예시 2: 유튜브 스크립트 ─────────────────────────────────
    print("=" * 55)
    print("예시 2: 60초 유튜브 쇼츠 스크립트")
    print("=" * 55)
    result = ai.run(
        skill="script_writing",
        topic="ChatGPT로 하루 2시간 아끼는 방법",
        extra_args={"duration": 60}
    )
    print(result["response"][:800] + "...\n")

    # ── 예시 3: 시스템 체크 ─────────────────────────────────────
    print("=" * 55)
    print("예시 3: 시스템 헬스체크")
    print("=" * 55)
    ai.run(skill="check_system")


if __name__ == "__main__":
    main()
