"""
Golden Story AI — Main Entry Point
====================================
CLI + Interactive mode for Golden Story AI
"""
import sys
import os
import argparse
import json
import logging
from pathlib import Path

# Logging setup
logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

# Load .env
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

from golden_story import GoldenStoryAI

BANNER = """
╔══════════════════════════════════════════════════════════╗
║          ✨  G O L D E N  S T O R Y  A I  ✨            ║
║     AI-Powered Creative Storytelling & Narrative         ║
╚══════════════════════════════════════════════════════════╝
"""

SKILL_HELP = """
Available Skills:
  brand_narrative   브랜드 스토리 + 핵심 메시지 + 즉시 사용 카피
  script_writing    YouTube/Reels/광고 스크립트
  copywriting       헤드라인, CTA, 광고 문구 (A/B/C 3가지)
  check_system      시스템 헬스체크
  update_system     최적화 권고 리포트
"""


def interactive_mode(ai: GoldenStoryAI):
    """대화형 모드"""
    print(BANNER)
    print("대화형 모드 시작. 'exit'로 종료, 'skills'로 스킬 목록 확인\n")

    while True:
        try:
            user_input = input("📝 요청 > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "종료"):
                print("👋 Golden Story AI를 종료합니다.")
                break
            if user_input.lower() in ("skills", "스킬"):
                print(f"\n사용 가능한 스킬: {', '.join(ai.list_skills())}\n")
                continue
            if user_input.lower() in ("status", "상태"):
                status = ai.status()
                print(f"\n시스템 상태:\n{json.dumps(status, ensure_ascii=False, indent=2)}\n")
                continue

            # 스킬 명령어 파싱: /skill_name 주제
            skill = "brand_narrative"
            topic = user_input
            if user_input.startswith("/"):
                parts = user_input[1:].split(" ", 1)
                skill = parts[0]
                topic = parts[1] if len(parts) > 1 else ""

            print(f"\n🌀 '{skill}' 실행 중... ({topic[:50]})\n")
            result = ai.run(skill=skill, topic=topic)

            print("─" * 60)
            print(result["response"])
            print("─" * 60)
            print(f"✅ 완료 | 제공자: {result.get('provider', '?')} | {result.get('elapsed_sec', 0)}초\n")

        except KeyboardInterrupt:
            print("\n👋 종료합니다.")
            break
        except Exception as e:
            print(f"❌ 오류: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Golden Story AI — AI-powered Creative Storytelling",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=SKILL_HELP
    )
    parser.add_argument("--skill", "-s", default=None,
                        help="실행할 스킬 이름 (예: brand_narrative, script_writing)")
    parser.add_argument("--topic", "-t", default="",
                        help="스킬의 주제/입력 (예: 'AI 생산성 앱')")
    parser.add_argument("--provider", "-p", default=None,
                        help="AI 제공자 강제 (gemini | claude | openai | groq | openrouter)")
    parser.add_argument("--duration", "-d", type=int, default=60,
                        help="스크립트 길이 (초, 기본: 60)")
    parser.add_argument("--output", "-o", default=None,
                        help="결과 저장 파일 경로 (.md 또는 .txt)")
    parser.add_argument("--list-skills", action="store_true",
                        help="사용 가능한 스킬 목록 출력")
    parser.add_argument("--status", action="store_true",
                        help="시스템 상태 출력")
    parser.add_argument("--json", action="store_true",
                        help="JSON 형식으로 출력")

    args = parser.parse_args()

    ai = GoldenStoryAI()

    # 스킬 목록
    if args.list_skills:
        print("사용 가능한 스킬:")
        for s in ai.list_skills():
            print(f"  • {s}")
        return

    # 상태 출력
    if args.status:
        status = ai.status()
        print(json.dumps(status, ensure_ascii=False, indent=2))
        return

    # 스킬 실행
    if args.skill:
        print(BANNER) if not args.json else None
        print(f"🌀 '{args.skill}' 실행 중...") if not args.json else None

        try:
            result = ai.run(
                skill=args.skill,
                topic=args.topic,
                extra_args={"duration": args.duration},
                force_provider=args.provider
            )

            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print("\n" + "═" * 60)
                print(result["response"])
                print("═" * 60)
                print(f"✅ 완료 | AI: {result.get('provider', '?')} | {result.get('elapsed_sec', 0)}초")
                if result.get("fallback"):
                    print("⚠️ (폴백 모드로 실행됨)")

            # 파일 저장
            if args.output:
                Path(args.output).parent.mkdir(parents=True, exist_ok=True)
                Path(args.output).write_text(result["response"], encoding="utf-8")
                print(f"💾 저장됨: {args.output}")

        except Exception as e:
            print(f"❌ 실행 실패: {e}")
            sys.exit(1)
    else:
        # 인자 없으면 대화형 모드
        interactive_mode(ai)


if __name__ == "__main__":
    main()
