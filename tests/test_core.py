"""
tests/test_core.py — Golden Story AI 유닛 테스트
"""
import sys
import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

# 경로 설정
sys.path.insert(0, str(Path(__file__).parent.parent))

from golden_story.router import GoldenStoryRouter, MODEL_CATALOG, SKILL_PROVIDER_MAP
from golden_story.core import GoldenStoryAI


class TestRouter:
    """GoldenStoryRouter 테스트"""

    def test_model_catalog_structure(self):
        """모든 제공자에 필수 키가 있는지 확인"""
        required_keys = {"recommended", "flagship", "endpoint", "key_env"}
        for provider, info in MODEL_CATALOG.items():
            assert required_keys.issubset(info.keys()), f"{provider} 카탈로그 불완전"

    def test_skill_provider_map(self):
        """스킬-제공자 매핑에 default가 있는지 확인"""
        assert "default" in SKILL_PROVIDER_MAP

    def test_router_init_no_keys(self):
        """API 키 없어도 초기화 성공하는지 확인"""
        with patch.dict(os.environ, {}, clear=True):
            router = GoldenStoryRouter()
            assert router is not None

    def test_router_status(self):
        """status() 반환 형식 확인"""
        router = GoldenStoryRouter()
        status = router.status()
        assert isinstance(status, dict)
        for provider in status.values():
            assert "configured" in provider
            assert "available_keys" in provider

    def test_no_keys_raises_on_route(self):
        """API 키 없으면 RuntimeError 발생 확인"""
        with patch.dict(os.environ, {}, clear=True):
            router = GoldenStoryRouter()
            with pytest.raises(RuntimeError):
                router.route("test prompt", "test system", skill="brand_narrative")


class TestGoldenStoryAI:
    """GoldenStoryAI 테스트"""

    def test_init(self):
        """AI 엔진 초기화"""
        ai = GoldenStoryAI()
        assert ai is not None
        assert ai.router is not None

    def test_list_skills(self):
        """스킬 목록 반환"""
        ai = GoldenStoryAI()
        skills = ai.list_skills()
        assert isinstance(skills, list)
        # 기본 스킬들이 있는지 확인
        expected = {"brand_narrative", "script_writing", "check_system"}
        assert expected.issubset(set(skills)), f"기본 스킬 누락: {expected - set(skills)}"

    def test_status_structure(self):
        """status() 반환 형식"""
        ai = GoldenStoryAI()
        status = ai.status()
        assert "available_skills" in status
        assert "router_status" in status
        assert "version" in status

    def test_build_prompt_brand(self):
        """브랜드 내러티브 프롬프트 생성"""
        ai = GoldenStoryAI()
        prompt = ai._build_prompt("brand_narrative", "테스트 브랜드", {})
        assert "테스트 브랜드" in prompt
        assert len(prompt) > 100

    def test_build_prompt_script(self):
        """스크립트 프롬프트 생성"""
        ai = GoldenStoryAI()
        prompt = ai._build_prompt("script_writing", "AI 앱", {"duration": 30})
        assert "AI 앱" in prompt
        assert "30" in prompt

    def test_check_system_skill(self):
        """check_system 스킬이 로컬 실행 가능한지 확인"""
        ai = GoldenStoryAI()
        if "check_system" in ai.list_skills():
            result = ai.run(skill="check_system", topic="")
            assert "response" in result
            assert isinstance(result["response"], str)


class TestModelCatalog:
    """모델 카탈로그 유효성 테스트"""

    def test_all_providers_have_endpoints(self):
        for provider, info in MODEL_CATALOG.items():
            assert info["endpoint"].startswith("https://"), f"{provider} endpoint 형식 오류"

    def test_recommended_in_model_list(self):
        """recommended 모델이 정상 문자열인지"""
        for provider, info in MODEL_CATALOG.items():
            assert isinstance(info["recommended"], str)
            assert len(info["recommended"]) > 3, f"{provider} recommended 모델명 너무 짧음"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
