from __future__ import annotations

import json
from email.utils import formatdate
from unittest.mock import Mock

import pytest
import requests
from loyalty_radar import translation
from loyalty_radar.i18n import load_catalog
from loyalty_radar.public_audit import _localized_title
from loyalty_radar.translation import (
    GooglePublicProvider,
    OpenAICompatibleProvider,
    localize_report,
)


class ScriptedProvider:
    name = "fixture"
    model = "v1"

    def __init__(self, *outcomes):
        self.outcomes = iter(outcomes)
        self.calls = []

    def translate_batch(self, texts, source_locale, target_locale):
        self.calls.append((list(texts), source_locale, target_locale))
        outcome = next(self.outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def report(*titles):
    return {"items": [{"original": {"title": title}} for title in titles]}


def titles(payload, locale="zh-CN"):
    return [item["localized"][locale]["title"] for item in payload["items"]]


def http_error(status, retry_after=None, message="request failed"):
    response = requests.Response()
    response.status_code = status
    if retry_after is not None:
        response.headers["Retry-After"] = retry_after
    return requests.HTTPError(message, response=response)


@pytest.mark.parametrize("retry_after, attempts", [(None, 3), ("120", 1)])
def test_rate_limit_stops_remaining_batches_and_render_can_retry(tmp_path, retry_after, attempts):
    payload = report("First offer", "Second offer", "Third offer")
    provider = ScriptedProvider(*(http_error(429, retry_after) for _ in range(attempts)))
    cache = tmp_path / "cache.json"
    health = localize_report(payload, "zh-CN", provider, cache_path=cache, batch_size=1)
    assert health.request_attempts == len(provider.calls) == attempts
    assert health.failed == 3 and health.translated == 0
    assert json.loads(cache.read_text(encoding="utf-8")) == {}
    recovered = localize_report(payload, "zh-CN", ScriptedProvider(["第一项优惠", "第二项优惠", "第三项优惠"]), cache_path=cache)
    assert recovered.failed == 0 and recovered.translated == 3


@pytest.fixture(autouse=True)
def no_network_or_sleep(monkeypatch):
    monkeypatch.setattr(requests, "get", Mock(side_effect=AssertionError("Unexpected network")))
    monkeypatch.setattr(requests, "post", Mock(side_effect=AssertionError("Unexpected network")))
    sleep = Mock()
    monkeypatch.setattr(translation.time, "sleep", sleep)
    return sleep


@pytest.mark.parametrize("invalid", ["", "  ", None, 123, {}, "Still in English"])
def test_batch_validation_is_atomic(tmp_path, invalid):
    payload = report("First offer", "Second offer", "Third offer")
    provider = ScriptedProvider(["第一项优惠", invalid, "第三项优惠"])
    cache = tmp_path / "cache.json"

    health = localize_report(payload, "zh-CN", provider, cache_path=cache)

    assert health.translated == 0
    assert health.failed == 3
    assert health.request_attempts == 1
    assert json.loads(cache.read_text(encoding="utf-8")) == {}
    assert titles(payload) == [load_catalog("zh-CN").text("fallback.translation_failed")] * 3


@pytest.mark.parametrize(
    "invalid", ["中文", ["第一项优惠"], {"0": "第一项优惠", "1": "第二项优惠"}]
)
def test_invalid_batch_shape_is_not_cached(tmp_path, invalid):
    payload = report("First offer", "Second offer")
    cache = tmp_path / "cache.json"
    health = localize_report(payload, "zh-CN", ScriptedProvider(invalid), cache_path=cache)
    assert health.failed == 2
    assert health.translated == 0
    assert json.loads(cache.read_text(encoding="utf-8")) == {}


def test_same_text_is_translated_once_across_fields_events_and_evidence(tmp_path):
    payload = report("First offer", "Second offer", "First offer")
    payload["items"][0]["original"]["summary"] = "Second offer"
    payload["items"][0]["evidence"] = [
        {"original": {"title": "First offer", "summary": "Third offer"}}
    ]
    provider = ScriptedProvider(["第一项优惠", "第二项优惠"], ["第三项优惠"])
    progress = Mock()

    health = localize_report(
        payload,
        "zh-CN",
        provider,
        cache_path=tmp_path / "cache.json",
        batch_size=2,
        progress=progress,
    )

    assert provider.calls == [
        (["First offer", "Second offer"], "auto", "zh-CN"),
        (["Third offer"], "auto", "zh-CN"),
    ]
    assert health.requested == health.translated == 6
    assert titles(payload) == ["第一项优惠", "第二项优惠", "第一项优惠"]
    assert payload["items"][0]["localized"]["zh-CN"]["summary"] == "第二项优惠"
    assert payload["items"][0]["evidence"][0]["localized"]["zh-CN"] == {
        "title": "第一项优惠",
        "summary": "第三项优惠",
    }
    assert progress.call_args_list == [((1, 2),), ((2, 2),)]


@pytest.mark.parametrize(
    "locale,original,translated",
    [("zh-CN", "First offer", "第一项优惠"), ("en", "第一项优惠", "First offer")],
)
def test_failed_report_can_recover_after_serialization(tmp_path, locale, original, translated):
    payload = report(original)
    cache = tmp_path / "cache.json"
    first = localize_report(payload, locale, ScriptedProvider(http_error(403)), cache_path=cache)
    assert first.failed == 1
    assert _localized_title(payload["items"][0], locale) == ""
    payload = json.loads(json.dumps(payload))

    retry = ScriptedProvider([translated])
    recovered = localize_report(payload, locale, retry, cache_path=cache)

    assert titles(payload, locale) == [translated]
    assert recovered.translated == 1
    assert recovered.failed == 0
    assert len(retry.calls) == 1
    assert _localized_title(payload["items"][0], locale) == translated
    assert payload["translation_health"][locale]["failed"] == 0


def test_valid_cache_survives_reordering_and_new_occurrences(tmp_path):
    cache = tmp_path / "cache.json"
    localize_report(
        report("First offer", "Second offer"),
        "zh-CN",
        ScriptedProvider(["第一项优惠", "第二项优惠"]),
        cache_path=cache,
    )
    payload = report("Second offer", "First offer", "Second offer")
    provider = ScriptedProvider()

    health = localize_report(payload, "zh-CN", provider, cache_path=cache)

    assert titles(payload) == ["第二项优惠", "第一项优惠", "第二项优惠"]
    assert health.cache_hits == 3
    assert health.failed == health.translated == health.request_attempts == 0
    assert provider.calls == []


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        "",
        "Still in English",
        "Translation unavailable. Open the source to review the original.",
        "翻译不可用，请打开来源查看原文。",
    ],
)
def test_invalid_cache_entry_is_replaced_only_on_success(tmp_path, invalid):
    cache = tmp_path / "cache.json"
    provider = ScriptedProvider(http_error(403))
    key = translation._cache_key(provider, "auto", "zh-CN", "First offer")
    cache.write_text(json.dumps({key: invalid}))

    failed = localize_report(report("First offer"), "zh-CN", provider, cache_path=cache)
    assert failed.failed == 1
    assert failed.cache_hits == 0
    assert json.loads(cache.read_text(encoding="utf-8")) == {}

    recovered = localize_report(
        report("First offer"), "zh-CN", ScriptedProvider(["第一项优惠"]), cache_path=cache
    )
    assert recovered.translated == 1
    assert json.loads(cache.read_text(encoding="utf-8")) == {key: "第一项优惠"}


@pytest.mark.parametrize(
    "error",
    [
        requests.Timeout(),
        requests.ConnectionError(),
        http_error(408),
        http_error(429),
        http_error(500),
        http_error(502),
        http_error(503),
        http_error(504),
    ],
)
def test_transient_failure_retries_and_recovers(tmp_path, no_network_or_sleep, error):
    provider = ScriptedProvider(error, ["第一项优惠", "第二项优惠"])
    payload = report("First offer", "Second offer")

    health = localize_report(payload, "zh-CN", provider, cache_path=tmp_path / "cache.json")

    assert titles(payload) == ["第一项优惠", "第二项优惠"]
    assert health.request_attempts == 2
    assert health.failed == 0
    assert no_network_or_sleep.call_args_list == [((1.0,),)]


def test_retry_budget_is_bounded_and_later_batches_still_run(tmp_path, no_network_or_sleep):
    provider = ScriptedProvider(
        requests.Timeout(), requests.Timeout(), requests.Timeout(), ["第二项优惠"]
    )
    payload = report("First offer", "Second offer")
    cache = tmp_path / "cache.json"
    progress = Mock()

    health = localize_report(
        payload, "zh-CN", provider, cache_path=cache, batch_size=1, progress=progress
    )

    assert health.failed == health.translated == 1
    assert health.request_attempts == 4
    assert titles(payload)[1] == "第二项优惠"
    assert list(json.loads(cache.read_text(encoding="utf-8")).values()) == ["第二项优惠"]
    assert no_network_or_sleep.call_args_list == [((1.0,),), ((2.0,),)]
    assert progress.call_count == 2


@pytest.mark.parametrize("retry_after", ["7", formatdate(1_700_000_007, usegmt=True)])
def test_retry_after_seconds_and_http_date_are_respected(
    tmp_path, monkeypatch, no_network_or_sleep, retry_after
):
    monkeypatch.setattr(translation.time, "time", lambda: 1_700_000_000)
    provider = ScriptedProvider(http_error(429, retry_after), ["第一项优惠"])
    health = localize_report(
        report("First offer"), "zh-CN", provider, cache_path=tmp_path / "cache.json"
    )
    assert health.failed == 0
    no_network_or_sleep.assert_called_once_with(7.0)


def test_long_retry_after_stops_instead_of_retrying_early(tmp_path, no_network_or_sleep):
    provider = ScriptedProvider(http_error(429, "86400"))
    health = localize_report(
        report("First offer"), "zh-CN", provider, cache_path=tmp_path / "cache.json"
    )
    assert health.failed == health.request_attempts == 1
    no_network_or_sleep.assert_not_called()


@pytest.mark.parametrize("retry_after", ["not-a-date", "-2", "NaN", "inf"])
def test_invalid_retry_after_uses_bounded_backoff(tmp_path, no_network_or_sleep, retry_after):
    provider = ScriptedProvider(http_error(429, retry_after), ["第一项优惠"])
    health = localize_report(
        report("First offer"), "zh-CN", provider, cache_path=tmp_path / "cache.json"
    )
    assert health.failed == 0
    no_network_or_sleep.assert_called_once_with(1.0)


@pytest.mark.parametrize(
    "error",
    [
        http_error(400),
        http_error(401),
        http_error(403),
        http_error(404),
        http_error(422),
        http_error(501),
        requests.exceptions.SSLError("bad certificate"),
        ValueError("invalid output"),
    ],
)
def test_permanent_failures_are_not_retried(tmp_path, no_network_or_sleep, error):
    provider = ScriptedProvider(error)
    health = localize_report(
        report("First offer"), "zh-CN", provider, cache_path=tmp_path / "cache.json"
    )
    assert health.failed == health.request_attempts == 1
    assert len(provider.calls) == 1
    no_network_or_sleep.assert_not_called()


@pytest.mark.parametrize("error_kind", ["http", "timeout", "invalid"])
def test_errors_do_not_persist_credentials_or_request_content(tmp_path, error_kind, capsys):
    detail = "https://name:secret-password@example.com/?api_key=secret-query Authorization: Bearer secret-token"
    error = {
        "http": http_error(401, message=detail),
        "timeout": requests.Timeout(detail),
        "invalid": ValueError(detail),
    }[error_kind]
    cache = tmp_path / "cache.json"
    payload = report("First offer")
    provider = ScriptedProvider(error, error, error)

    health = localize_report(payload, "zh-CN", provider, cache_path=cache)

    assert health.failed == 1
    assert health.errors
    captured = capsys.readouterr()
    persisted = json.dumps(payload) + cache.read_text(encoding="utf-8") + captured.out + captured.err
    for secret in ("secret-password", "secret-query", "secret-token", "Authorization"):
        assert secret not in persisted
    assert type(error).__name__ in health.errors[0]


@pytest.mark.parametrize("invalid", [None, 123, {}, ""])
def test_openai_provider_does_not_coerce_invalid_values(monkeypatch, invalid):
    response = Mock()
    response.json.return_value = {
        "choices": [{"message": {"content": json.dumps(["第一项优惠", invalid])}}]
    }
    monkeypatch.setattr(requests, "post", Mock(return_value=response))
    with pytest.raises(ValueError):
        OpenAICompatibleProvider(api_key="fixture-key").translate_batch(
            ["First offer", "Second offer"], "auto", "zh-CN"
        )


def test_google_provider_does_not_coerce_null_segments(monkeypatch):
    response = Mock()
    response.json.return_value = [[[None, "First offer"]]]
    monkeypatch.setattr(requests, "get", Mock(return_value=response))
    with pytest.raises(ValueError):
        GooglePublicProvider().translate_batch(["First offer"], "auto", "zh-CN")


@pytest.mark.parametrize(
    "locale,placeholder",
    [
        ("zh-CN", "翻译不可用，请打开来源查看原文。"),
        ("en", "Translation unavailable. Open the source to review the original."),
    ],
)
def test_provider_failure_placeholder_is_never_cached(tmp_path, locale, placeholder):
    original = "First offer" if locale == "zh-CN" else "第一项优惠"
    cache = tmp_path / "cache.json"
    health = localize_report(
        report(original), locale, ScriptedProvider([placeholder]), cache_path=cache
    )
    assert health.failed == 1
    assert json.loads(cache.read_text(encoding="utf-8")) == {}
