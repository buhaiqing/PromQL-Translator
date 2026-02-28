import os
import pytest
from app.models import TranslationRequest
from app.translator import AlertRuleTranslator
from dotenv import load_dotenv

load_dotenv(override=True) # override=True 确保覆盖现有环境变量


api_key = os.environ.get("OPENAI_API_KEY", "test-key")


def test_translator_init():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")
    assert translator.api_key == api_key
    assert translator.model == "qwen-flash"
    assert translator.system_prompt is not None
    assert "Prometheus and PromQL specialist" in translator.system_prompt


@pytest.mark.asyncio
async def test_translate_success():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    request = TranslationRequest(
        natural_language="Alert when CPU usage is above 80%",
        metric_name=None,
        additional_context=None,
    )

    response = await translator.translate(request)

    assert response.success is True
    assert response.promql is not None


@pytest.mark.asyncio
async def test_translate_with_metric_name():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    request = TranslationRequest(
        natural_language="Alert when memory is high",
        metric_name="custom_memory_usage",
        additional_context=None,
    )

    response = await translator.translate(request)

    assert response.success is True


@pytest.mark.asyncio
async def test_translate_with_additional_context():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    request = TranslationRequest(
        natural_language="Service is down",
        metric_name=None,
        additional_context="Use up metric with job label",
    )

    response = await translator.translate(request)

    assert response.success is True


def test_clean_promql():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    tests = [
        ("`expr: up == 0", "up == 0"),
        ("up == 0\n", "up == 0"),
        ("up == 0;  ", "up == 0"),
        ("up == 0.", "up == 0"),
        ("```promql\nup == 0\n```", "up == 0"),
    ]

    for input_text, expected in tests:
        result = translator._clean_promql(input_text)
        assert result == expected, f"Expected '{expected}', got '{result}'"


def test_build_user_prompt():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    request = TranslationRequest(
        natural_language="CPU above 80%",
        metric_name="node_cpu_usage",
        additional_context="Use node_exporter",
    )

    prompt = translator._build_user_prompt(request)

    assert "CPU above 80%" in prompt
    assert "node_cpu_usage" in prompt
    assert "node_exporter" in prompt


def test_system_prompt_format():
    translator = AlertRuleTranslator(api_key=api_key, model="qwen-flash")

    system_prompt = translator.system_prompt

    assert "Prometheus" in system_prompt
    assert "PromQL" in system_prompt
    assert "rate()" in system_prompt or "increase()" in system_prompt
    assert "Alert" in system_prompt
