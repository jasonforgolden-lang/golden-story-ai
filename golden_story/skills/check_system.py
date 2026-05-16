"""
Skill: check_system
시스템 전체 헬스체크 — AI 라우터, 스킬 목록, 설정 상태 점검
"""
import time
from pathlib import Path
from typing import Dict, Any


def execute(topic: str = "", router=None, **kwargs) -> Dict[str, Any]:
    """시스템 헬스체크 실행"""
    print("🔍 Golden Story AI — 시스템 헬스체크 시작")
    print()

    results = {}

    # 1. AI 라우터 상태
    print("1️⃣  AI 라우터 점검...")
    if router:
        router_status = router.status()
        configured = [p for p, s in router_status.items() if s["configured"]]
        missing = [p for p, s in router_status.items() if not s["configured"]]
        print(f"   ✅ 활성 제공자: {', '.join(configured) if configured else '없음'}")
        if missing:
            print(f"   ⚠️ 키 없음: {', '.join(missing)}")
        results["router"] = {"configured": configured, "missing": missing}

        # 레이턴시 테스트
        print("   🧪 응답 속도 테스트...")
        start = time.time()
        try:
            test = router.route("ping: 숫자 1만 응답.", "One word only.", skill="check_system")
            latency = int((time.time() - start) * 1000)
            print(f"   ✅ 응답 {latency}ms | 모델: {test.get('provider', '?')}")
            results["latency_ms"] = latency
            results["active_provider"] = test.get("provider")
        except Exception as e:
            print(f"   ❌ 테스트 실패: {e}")
            results["latency_ms"] = -1

    # 2. 스킬 파일 확인
    print("2️⃣  스킬 목록 점검...")
    skills_dir = Path(__file__).parent
    skills = [f.stem for f in skills_dir.glob("*.py") if not f.name.startswith("_")]
    print(f"   ✅ 등록된 스킬: {len(skills)}개")
    for s in skills:
        print(f"      • {s}")
    results["skills"] = skills

    # 3. 설정 파일
    print("3️⃣  설정 파일 점검...")
    config_dir = Path(__file__).parent.parent.parent / "config"
    env_file = Path(__file__).parent.parent.parent / ".env"
    print(f"   {'✅' if env_file.exists() else '⚠️'} .env: {'있음' if env_file.exists() else '없음 (.env.example 복사 필요)'}")
    print(f"   {'✅' if config_dir.exists() else '❌'} config/: {'있음' if config_dir.exists() else '없음'}")

    # 최종 점수
    print()
    print("=" * 50)
    score = 0
    if configured:
        score += 50
    if len(skills) >= 3:
        score += 30
    if env_file.exists():
        score += 20
    grade = "🟢 우수" if score >= 80 else "🟡 보통" if score >= 50 else "🔴 설정 필요"
    print(f"📊 시스템 점수: {score}/100 {grade}")
    print("=" * 50)

    response_text = f"시스템 헬스체크 완료\n점수: {score}/100 {grade}\n활성 AI: {', '.join(configured) if configured else '없음'}\n등록 스킬: {len(skills)}개"

    return {
        "response": response_text,
        "provider": "local",
        "skill": "check_system",
        "elapsed_sec": 0,
        "data": results
    }
