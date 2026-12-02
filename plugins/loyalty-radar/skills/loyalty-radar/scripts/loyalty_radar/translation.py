"""Batch translation providers with locale-safe caching."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Protocol

import requests

from .i18n import load_catalog, normalize_locale
from .paths import translation_cache_path

GOOGLE_PUBLIC_URL = "https://translate.googleapis.com/translate_a/single"
_MAX_ATTEMPTS = 3
_MAX_RETRY_DELAY = 30.0
_RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}


@dataclass
class TranslationHealth:
    provider: str
    model: str
    target_locale: str
    requested: int = 0
    cache_hits: int = 0
    translated: int = 0
    passthrough: int = 0
    failed: int = 0
    request_attempts: int = 0
    cache_path: str = ""
    errors: list[str] = field(default_factory=list)


class TranslationProvider(Protocol):
    name: str
    model: str

    def translate_batch(self, texts: list[str], source_locale: str, target_locale: str) -> list[str]: ...


class GooglePublicProvider:
    name = "google-public"
    model = "translate.googleapis.com"

    def __init__(self, timeout: int = 25) -> None:
        self.timeout = timeout

    def translate_batch(self, texts: list[str], source_locale: str, target_locale: str) -> list[str]:
        results: list[str] = []
        target = "zh-CN" if target_locale == "zh-CN" else "en"
        for value in texts:
            response = requests.get(
                GOOGLE_PUBLIC_URL,
                params={"client": "gtx", "sl": source_locale, "tl": target, "dt": "t", "q": value},
                headers={"User-Agent": "Loyalty-Radar/0.1 (+https://github.com/lonelydoctor/loyalty-radar)"},
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
            segments = payload[0] if isinstance(payload, list) and payload else []
            if not isinstance(segments, list) or not segments or any(
                not isinstance(row, list) or not row or not isinstance(row[0], str)
                for row in segments
            ):
                raise ValueError("Google provider returned invalid translation segments")
            results.append("".join(row[0] for row in segments))
        return results


class OpenAICompatibleProvider:
    name = "openai-compatible"

    def __init__(self, base_url: str | None = None, api_key: str | None = None, model: str | None = None, timeout: int = 60) -> None:
        self.base_url = (base_url or os.environ.get("LOYALTY_RADAR_OPENAI_BASE_URL") or "http://localhost:11434/v1").rstrip("/")
        self.api_key = api_key if api_key is not None else os.environ.get("LOYALTY_RADAR_OPENAI_API_KEY", "")
        self.model = model or os.environ.get("LOYALTY_RADAR_TRANSLATION_MODEL", "qwen2.5:7b")
        self.timeout = timeout

    def translate_batch(self, texts: list[str], source_locale: str, target_locale: str) -> list[str]:
        instruction = (
            "Translate each JSON array element faithfully for a loyalty-program intelligence report. "
            f"Target locale: {target_locale}. Preserve brands, handles, dates, numbers, URLs, and card names. "
            "Return only a JSON array of strings with the same length and order."
        )
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json={
                "model": self.model,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": json.dumps(texts, ensure_ascii=False)},
                ],
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()
        if content.startswith("```"):
            content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content, flags=re.S)
        values = json.loads(content)
        return _validate_rows(values, len(texts))


class NoneProvider:
    name = "none"
    model = "none"

    def translate_batch(self, texts: list[str], source_locale: str, target_locale: str) -> list[str]:
        raise RuntimeError("Translation is disabled")


def create_provider(name: str, **kwargs: Any) -> TranslationProvider:
    if name == "google-public":
        return GooglePublicProvider(timeout=int(kwargs.get("timeout", 25)))
    if name == "openai-compatible":
        return OpenAICompatibleProvider(
            base_url=kwargs.get("base_url"),
            api_key=kwargs.get("api_key"),
            model=kwargs.get("model"),
            timeout=int(kwargs.get("timeout", 60)),
        )
    if name == "none":
        return NoneProvider()
    raise ValueError(f"Unknown translation provider: {name}")


def _is_target_language(text: str, locale: str) -> bool:
    if not text.strip():
        return True
    cjk = len(re.findall(r"[\u3400-\u9fff]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    if not cjk and not latin:
        return not any(character.isalpha() for character in text)
    if locale == "zh-CN":
        return cjk > 0
    return latin > 0 and cjk == 0


def _load_cache(path: Path) -> dict[str, str]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload if isinstance(payload, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def _save_cache(path: Path, cache: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def _cache_key(provider: TranslationProvider, source_locale: str, target_locale: str, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return f"{provider.name}|{provider.model}|{source_locale}|{target_locale}|{digest}"


def _validate_rows(values: Any, expected: int) -> list[str]:
    if not isinstance(values, list) or len(values) != expected:
        raise ValueError("Translation provider returned an invalid translation array")
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError("Translation provider returned an invalid translation string")
    return [value.strip() for value in values]


def _valid_translation(value: Any, original: str, target: str, placeholders: set[str]) -> bool:
    if not isinstance(value, str) or not value.strip() or value.strip() in placeholders:
        return False
    if not any(character.isalpha() for character in original):
        return True
    if value.strip().casefold() == original.strip().casefold():
        return False
    # Brand-heavy translations may contain more Latin letters than Chinese characters.
    return _is_target_language(value, target)


def _retry_delay(exc: Exception, attempt: int) -> float | None:
    if isinstance(exc, requests.exceptions.SSLError):
        return None
    if isinstance(exc, requests.HTTPError):
        response = exc.response
        if response is None or response.status_code not in _RETRYABLE_STATUS_CODES:
            return None
        retry_after = response.headers.get("Retry-After", "").strip()
        if retry_after:
            try:
                if re.fullmatch(r"[0-9]+", retry_after):
                    wait = float(retry_after)
                else:
                    retry_at = parsedate_to_datetime(retry_after)
                    if retry_at.tzinfo is None:
                        retry_at = retry_at.replace(tzinfo=UTC)
                    wait = max(0.0, retry_at.timestamp() - time.time())
                # Do not ignore a long server cooldown by retrying earlier than requested.
                return wait if wait <= _MAX_RETRY_DELAY else None
            except (TypeError, ValueError, OverflowError):
                pass
    elif not isinstance(exc, (requests.Timeout, requests.ConnectionError)):
        return None
    return min(2.0 ** (attempt - 1), _MAX_RETRY_DELAY)


def _translate_with_retry(
    provider: TranslationProvider, texts: list[str], target: str, health: TranslationHealth
) -> list[str]:
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        health.request_attempts += 1
        try:
            return provider.translate_batch(texts, "auto", target)
        except Exception as exc:  # noqa: BLE001
            wait = _retry_delay(exc, attempt)
            if attempt == _MAX_ATTEMPTS or wait is None:
                raise
            time.sleep(wait)
    raise AssertionError("Translation retry budget exhausted")


def _safe_error(exc: Exception) -> str:
    # Request exceptions can embed endpoint credentials, headers, or response bodies.
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        detail = f"HTTP {exc.response.status_code}"
    elif isinstance(exc, requests.Timeout):
        detail = "translation request timed out"
    elif isinstance(exc, requests.ConnectionError):
        detail = "translation connection failed"
    elif isinstance(exc, ValueError):
        detail = "invalid translation response"
    else:
        detail = "translation failed"
    return f"{type(exc).__name__}: {detail}"


def _postprocess_translation(value: str, original: str, target_locale: str) -> str:
    if target_locale != "zh-CN":
        return value
    replacements = {
        "转会奖金": "转点奖励",
        "转乘奖励": "转点奖励",
        "转移奖金": "转点奖励",
        "转账奖金": "转点奖励",
        "转会合作伙伴": "转点伙伴",
        "转乘合作伙伴": "转点伙伴",
        "转移合作伙伴": "转点伙伴",
        "总统圈地位": "President's Circle 会籍",
        "名片": "商业信用卡",
        "飞凡里程常客计划": "SkyMiles",
    }
    processed = value
    for source, target in replacements.items():
        processed = processed.replace(source, target)
    if "give it a miss" in original.casefold():
        processed = processed.replace("不要错过", "不建议转点")
    if "u.s. bank" in original.casefold() or "us bank" in original.casefold():
        processed = processed.replace("美国银行", "U.S. Bank")
        processed = processed.replace("U.S. Bank正在", "U.S. Bank 正在")
    if "capital one" in original.casefold():
        processed = processed.replace("第一资本", "Capital One")
    if "sapphire preferred" in original.casefold():
        processed = processed.replace("Sapphire 首选", "Sapphire Preferred")
        processed = re.sub(r"Sapphire Preferred(?=\d)", "Sapphire Preferred ", processed)
    if "rapid rewards" in original.casefold():
        processed = processed.replace("快速奖励", "Rapid Rewards")
        processed = processed.replace("Rapid Rewards积分", "Rapid Rewards 积分")
    if "accor" in original.casefold():
        processed = processed.replace("雅高航空", "雅高")
    for amount in re.findall(r"([0-9]+(?:\.[0-9]+)?)\s*(?:usd\s*)?(?:cents?|¢)", original, re.I):
        processed = processed.replace(f"{amount} 美元", f"{amount} 美分")
        processed = processed.replace(f"{amount}美元", f"{amount}美分")
    processed = re.sub(r"(?<=\d)(美元|美分|积分|里程)", r" \1", processed)
    return processed


def _postprocess_report_locale(payload: dict[str, Any], target_locale: str) -> None:
    if target_locale != "zh-CN":
        return
    for event in payload.get("items", []):
        original = event.get("original", {})
        localized = event.get("localized", {}).get(target_locale, {})
        for field_name in ("title", "summary", "why_it_matters"):
            if localized.get(field_name):
                localized[field_name] = _postprocess_translation(
                    str(localized[field_name]),
                    str(original.get(field_name) or ""),
                    target_locale,
                )
        for evidence in event.get("evidence", []):
            evidence_original = evidence.get("original", {})
            evidence_localized = evidence.get("localized", {}).get(target_locale, {})
            for field_name in ("title", "summary"):
                if evidence_localized.get(field_name):
                    evidence_localized[field_name] = _postprocess_translation(
                        str(evidence_localized[field_name]),
                        str(evidence_original.get(field_name) or ""),
                        target_locale,
                    )
        title_original = str(original.get("title") or "")
        summary_original = str(original.get("summary") or "")
        title_localized = str(localized.get("title") or "")
        if (
            "bonus points" in summary_original.casefold()
            and not re.search(r"[$€£]", title_original)
            and "元" in title_localized
        ):
            for amount in re.findall(r"\b\d[\d,]*(?:\.\d+)?\b", title_original):
                title_localized = title_localized.replace(f"{amount} 元", f"{amount} 点奖励积分")
                title_localized = title_localized.replace(f"{amount}元", f"{amount}点奖励积分")
            localized["title"] = title_localized


def _text_slots(payload: dict[str, Any]) -> list[tuple[dict[str, Any], str, str]]:
    slots: list[tuple[dict[str, Any], str, str]] = []
    for event in payload.get("items", []):
        original = event.get("original", {})
        for field_name in ("title", "summary", "why_it_matters"):
            slots.append((event, field_name, str(original.get(field_name) or "")))
        for evidence in event.get("evidence", []):
            evidence_original = evidence.get("original", {})
            for field_name in ("title", "summary"):
                slots.append((evidence, field_name, str(evidence_original.get(field_name) or "")))
    return slots


def localize_report(
    payload: dict[str, Any],
    locale: str,
    provider: TranslationProvider,
    *,
    cache_path: Path | None = None,
    batch_size: int = 20,
    delay: float = 0.0,
    progress: Callable[[int, int], None] | None = None,
) -> TranslationHealth:
    target = normalize_locale(locale)
    cache_file = cache_path or translation_cache_path()
    cache = _load_cache(cache_file)
    original_cache = cache.copy()
    catalog = load_catalog(target)
    health = TranslationHealth(provider.name, provider.model, target, cache_path=cache_file.name)
    placeholders = {
        load_catalog(language).text("fallback.translation_failed").strip()
        for language in ("en", "zh-CN")
    }
    pending: dict[str, tuple[str, list[tuple[dict[str, Any], str]]]] = {}

    for owner, field_name, original in _text_slots(payload):
        localized = owner.setdefault("localized", {}).setdefault(target, {})
        current = localized.get(field_name)
        if (
            isinstance(current, str) and current.strip()
            and current.strip() not in placeholders and _is_target_language(current, target)
        ):
            continue
        if not original:
            localized[field_name] = catalog.get("fallback.empty", "")
            health.passthrough += 1
            continue
        if _is_target_language(original, target):
            localized[field_name] = _postprocess_translation(original, original, target)
            health.passthrough += 1
            continue
        health.requested += 1
        key = _cache_key(provider, "auto", target, original)
        if _valid_translation(cache.get(key), original, target, placeholders):
            localized[field_name] = _postprocess_translation(cache[key].strip(), original, target)
            health.cache_hits += 1
            continue
        cache.pop(key, None)
        pending.setdefault(key, (original, []))[1].append((owner, field_name))

    rows = list(pending.items())
    effective_batch_size = max(1, batch_size)
    total_batches = (len(rows) + effective_batch_size - 1) // effective_batch_size
    rate_limit_error: requests.HTTPError | None = None
    for batch_index, start in enumerate(range(0, len(rows), effective_batch_size), start=1):
        batch = rows[start : start + effective_batch_size]
        try:
            if rate_limit_error is not None:
                raise rate_limit_error
            translated = _validate_rows(
                _translate_with_retry(provider, [row[1][0] for row in batch], target, health),
                len(batch),
            )
            prepared: list[str] = []
            for (_key, (original, _slots)), value in zip(batch, translated, strict=True):
                if not _valid_translation(value, original, target, placeholders):
                    raise ValueError("Translation provider returned untranslated or failed text")
                prepared.append(_postprocess_translation(value, original, target))
        except Exception as exc:  # noqa: BLE001
            if isinstance(exc, requests.HTTPError) and exc.response is not None and exc.response.status_code == 429:
                rate_limit_error = exc
            message = _safe_error(exc)
            if message not in health.errors:
                health.errors.append(message)
            placeholder = catalog.text("fallback.translation_failed")
            for _key, (_original, slots) in batch:
                for owner, field_name in slots:
                    owner.setdefault("localized", {}).setdefault(target, {})[field_name] = placeholder
                    health.failed += 1
        else:
            # Commit only after every result and glossary transformation has succeeded.
            for (key, (_original, slots)), value in zip(batch, prepared, strict=True):
                cache[key] = value
                for owner, field_name in slots:
                    owner.setdefault("localized", {}).setdefault(target, {})[field_name] = value
                    health.translated += 1
        if delay and rate_limit_error is None and start + effective_batch_size < len(rows):
            time.sleep(delay)
        if progress:
            progress(batch_index, total_batches)

    _postprocess_report_locale(payload, target)
    if cache != original_cache or provider.name != 'none':
        _save_cache(cache_file, cache)
    payload.setdefault("translation_health", {})[target] = asdict(health)
    return health
