"""English-first collection, publication, and historical locale compatibility."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from loyalty_radar import cli, engine
from loyalty_radar.config import initialize, load_settings, load_yaml
from loyalty_radar.i18n import load_catalog
from loyalty_radar.public_audit import PublicAuditError, audit_public_report
from loyalty_radar.schema import normalize_event
from loyalty_radar.translation import NoneProvider, localize_report
from test_growth_automation import load_script, public_event, public_report, public_site
from test_public_interfaces import AUDITED_AT, fixture_report


def english_report():
    payload = fixture_report()
    payload["locales"] = ["en"]
    for row in payload["items"]:
        row["localized"].pop("zh-CN")
    return payload


def test_public_workflow_never_uploads_full_collection_artifacts():
    workflow = load_yaml(public_site.ROOT / '.github/workflows/weekly-public-brief.yml')
    uploads = [step for step in workflow['jobs']['brief']['steps'] if str(step.get('uses', '')).startswith('actions/upload-artifact@')]
    full = [step for step in uploads if 'weekly-public-brief-full-' in step['with']['name']]
    assert len(full) == 1
    assert full[0]['if'] == 'always() && github.event.repository.private'


def test_default_provider_never_implicitly_uses_google():
    args = cli.build_parser().parse_args(["run"])
    settings = {"locale": "en", "translation": {"provider": "google-public"}}
    assert cli._provider(args, settings).name == "none"
    args.translation_provider = "google-public"
    assert cli._provider(args, settings).name == "google-public"
    args.translation_provider = "openai-compatible"
    assert cli._provider(args, settings).name == "openai-compatible"


def test_new_configuration_disables_translation(tmp_path):
    initialize(directory=tmp_path / "config")
    settings = load_settings(tmp_path / "config")
    assert settings["locale"] == "en"
    assert settings["translation"]["provider"] == "none"


@pytest.mark.parametrize("topic", ["offer", "policy_change", "transfer_bonus", "lounge", "status_match", "portal_stack", "statement_credit", "devaluation", "clawback", "bug", "datapoint", "industry_signal"])
def test_generated_english_why_never_needs_translation(topic):
    why = engine.build_why(
        ["Chase"], [], topic, "正常权益", ["credit_card"],
        ["cost_reimbursement_conflict"] if topic == "industry_signal" else [],
        "长期观察", locale="en",
    )
    assert why and not re.search(r"[\u3400-\u9fff]", why)


def test_public_weekly_collect_render_audit_has_no_translation_dependency(tmp_path, monkeypatch):
    catalog = [
        {"id": "cn", "language": "zh-CN", "priority": "P0", "enabled": True, "fetch_method": "rss"},
        {"id": "doctor-of-credit-cards", "language": "en", "priority": "P0", "enabled": True, "fetch_method": "rss"},
        {"id": "frequent-miler", "language": "en-US", "priority": "P0", "enabled": True, "fetch_method": "rss"},
    ]
    from loyalty_radar import public_audit, translation

    def combine(_ids):
        return copy.deepcopy(catalog), [SimpleNamespace(pack_id="core")]

    monkeypatch.setattr(cli, "combine_packs", combine)
    monkeypatch.setattr(public_audit, "combine_packs", combine)
    monkeypatch.setattr(cli, "load_settings", lambda _path: {"locale": "zh-CN", "translation": {"provider": "google-public"}})
    monkeypatch.setattr(translation.requests, "get", lambda *_a, **_kw: pytest.fail("Translation network request"))

    def collect(args):
        sources = load_yaml(Path(args.sources))["sources"]
        assert [row["id"] for row in sources] == ["doctor-of-credit-cards", "frequent-miler"]
        assert args.content_locale == "en"
        row = fixture_report()["items"][0]
        row["localized"] = {}
        row["evidence"] = []
        row["original"]["why_it_matters"] = engine.build_why(["Chase"], [], "offer", "正常权益", [], [], "直接可用", locale=args.content_locale)
        return [row], [{"source_id": sources[0]["id"], "status": "ok"}]

    monkeypatch.setattr(engine, "collect_all", collect)
    out = tmp_path / "run"
    assert cli.main(["run", "--preset", "public-weekly", "--max-sources", "1", "--no-image", "--output-dir", str(out), "--translation-cache", str(tmp_path / "cache.json")]) == 0
    payload = json.loads(next(out.glob("*.json")).read_text(encoding="utf-8"))
    assert payload["locales"] == ["en"]
    assert payload["source_language"] == "en"
    health = payload["translation_health"]["en"]
    assert health["provider"] == "none"
    assert health["failed"] == health["request_attempts"] == 0
    assert health["passthrough"] >= 3
    html = next(out.glob("*-en.html")).read_text(encoding="utf-8")
    assert load_catalog("en").text("fallback.translation_failed") not in html
    result = audit_public_report(payload)
    assert result["publication"]["locales"] == ["en"]
    assert result["health"]["configured_sources"] == 1
    assert result["health"]["p0_ok_rate"] == 1.0


def test_public_audit_accepts_only_declared_locales_and_keeps_old_bilingual():
    result = audit_public_report(english_report(), audited_at=AUDITED_AT)
    assert result["publication"]["locales"] == ["en"]
    assert set(result["items"][0]["localized"]) == {"en"}
    assert audit_public_report(fixture_report())["publication"]["locales"] == ["en", "zh-CN"]


def test_only_declared_translation_health_is_required():
    payload = english_report()
    payload["translation_health"] = {"zh-CN": {"failed": 3}}
    assert audit_public_report(payload)["publication"]["locales"] == ["en"]
    payload["translation_health"]["en"] = {"failed": 1}
    with pytest.raises(PublicAuditError, match="en has failed translations"):
        audit_public_report(payload)


def test_source_filter_cannot_add_non_english_sources_to_english_scope():
    payload = english_report()
    payload["source_language"] = "en"
    payload["source_filter"].append("us-credit-card-guide")
    with pytest.raises(PublicAuditError, match="unknown source IDs"):
        audit_public_report(payload)


def test_engine_collect_source_generates_english_explanations(tmp_path, monkeypatch):
    args = cli._effective_run_args(cli.build_parser().parse_args(["run", "--preset", "public-weekly"]))
    args.content_locale = "en"
    args.reference_date = engine.parse_datetime("2026-07-17T00:00:00Z")
    monkeypatch.setattr(engine, "http_get", lambda *_a, **_kw: """<rss><channel><item>
      <title>Chase offers a 25% transfer bonus to Flying Blue</title>
      <link>https://www.doctorofcredit.com/example-bonus/</link>
      <description>Check eligibility before transferring points.</description>
      <pubDate>Thu, 16 Jul 2026 19:00:00 GMT</pubDate>
      </item></channel></rss>""")
    source = {"id": "doctor-of-credit-cards", "name": "Doctor of Credit", "priority": "P0", "language": "en", "fetch_method": "rss", "url": "https://www.doctorofcredit.com/feed/"}
    rows, health = engine.collect_source(source, {"Chase": ["Chase"]}, {}, args)
    assert health.status == "ok" and len(rows) == 1
    payload = {"items": [normalize_event(engine.event_from_items(rows))]}
    localized = localize_report(payload, "en", NoneProvider(), cache_path=tmp_path / "cache.json")
    assert localized.requested == localized.failed == localized.request_attempts == 0
    assert "confirm award availability" in rows[0].why_it_matters


def test_explicit_translation_and_bilingual_rerender_are_supported(tmp_path, monkeypatch):
    class Provider:
        name = "fixture"
        model = "local"

        def translate_batch(self, texts, _source, target):
            assert target == "zh-CN"
            return ["中文译文：" + text for text in texts]

    monkeypatch.setattr(cli, "_provider", lambda *_args: Provider())
    path = tmp_path / "input.json"
    path.write_text(json.dumps(english_report()))
    options = ["render", "--input-json", str(path), "--locale", "en", "--locale", "zh-CN", "--translation-provider", "openai-compatible", "--translation-cache", str(tmp_path / "cache.json"), "--no-image"]
    assert cli.main(options) == 0
    translated = json.loads(path.read_text(encoding="utf-8"))
    assert translated["locales"] == ["en", "zh-CN"]
    assert translated["translation_health"]["zh-CN"]["translated"] > 0
    assert audit_public_report(translated)["publication"]["locales"] == ["en", "zh-CN"]
    monkeypatch.setattr(cli, "_provider", lambda *_args: NoneProvider())
    assert cli.main(options) == 0


def test_weekly_workflow_is_english_by_default_and_keeps_human_review():
    text = (public_site.ROOT / ".github/workflows/weekly-public-brief.yml").read_text(encoding="utf-8")
    assert "OPTIONS=(--locale en --translation-provider none)" in text
    assert "inputs.translation_provider || 'none'" in text
    assert "if: env.TRANSLATE_ZH == 'true'" in text
    assert "Required human review (Top 10)" in text
    assert "do not enable auto-merge" in text


@pytest.mark.parametrize("locales", [[], ["zh-CN"], ["en", "en"], ["en", "fr"], "en"])
def test_public_audit_rejects_bad_locale_declarations(locales):
    payload = english_report()
    payload["locales"] = locales
    with pytest.raises(PublicAuditError, match="locales"):
        audit_public_report(payload)


@pytest.mark.parametrize("damage, message", [
    ("health", "source ok rate"), ("date", "timestamp"),
    ("url", "HTTP"), ("duplicate", "duplicate"), ("privacy", "home path"),
    ("wrong-language", "incomplete en"), ("declared-zh", "incomplete zh-CN"),
])
def test_english_audit_preserves_public_gates(damage, message):
    payload = english_report()
    row = payload["items"][0]
    if damage == "health":
        payload["health"][0]["status"] = "failed"
    elif damage == "date":
        row["published_at"] = None
    elif damage == "url":
        row["url"] = "javascript:alert(1)"
    elif damage == "duplicate":
        payload["items"].append(copy.deepcopy(row))
    elif damage == "privacy":
        row["original"]["summary"] = "/" + "Users/private-account/private/report.txt"
    elif damage == "wrong-language":
        row["localized"]["en"]["title"] = "活动已经结束"
    else:
        payload["locales"] = ["en", "zh-CN"]
    with pytest.raises(PublicAuditError, match=message):
        audit_public_report(payload)


def test_explicit_chinese_failure_returns_failure_not_success(tmp_path):
    path = tmp_path / "input.json"
    path.write_text(json.dumps(english_report()))
    code = cli.main(["render", "--input-json", str(path), "--locale", "zh-CN", "--translation-provider", "none", "--translation-cache", str(tmp_path / "cache.json"), "--no-image"])
    assert code == 2
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["translation_health"]["zh-CN"]["failed"] > 0
    assert payload["items"][0]["localized"]["zh-CN"]["title"] == load_catalog("zh-CN").text("fallback.translation_failed")


@pytest.mark.parametrize("field", ["title", "summary", "why_it_matters"])
def test_cached_wrong_language_is_not_reused_as_english(tmp_path, field):
    payload = {"items": [{"original": {field: "中文内容"}, "localized": {"en": {field: "中文内容"}}}]}
    health = localize_report(payload, "en", NoneProvider(), cache_path=tmp_path / "cache.json")
    assert health.failed == 1
    assert payload["items"][0]["localized"]["en"][field] == load_catalog("en").text("fallback.translation_failed")


@pytest.mark.parametrize("title, failed", [("25% / 100,000", 0), ("こんにちは", 1), ("مرحبا", 1)])
def test_language_neutral_metrics_pass_but_other_scripts_do_not(tmp_path, title, failed):
    payload = {"items": [{"original": {"title": title}}]}
    health = localize_report(payload, "en", NoneProvider(), cache_path=tmp_path / "cache.json")
    assert health.failed == failed


def test_english_public_site_preserves_only_available_report_translations(tmp_path, monkeypatch):
    reports = tmp_path / "reports"
    old = audit_public_report(fixture_report())
    new = public_report([public_event()])
    new["publication"]["locales"] = ["en"]
    for row in new["items"]:
        row["localized"].pop("zh-CN")
    for week, payload in [("2026-W29", old), ("2026-W30", new)]:
        directory = reports / week
        directory.mkdir(parents=True)
        (directory / "report.json").write_text(json.dumps(payload))
    site = tmp_path / "site"
    public_site.build(site, reports, public_site.PACK_DIR)
    assert (site / "en/reports/2026-W30/index.html").is_file()
    assert not (site / "zh-CN/reports/2026-W30/index.html").exists()
    assert (site / "zh-CN/reports/2026-W29/index.html").is_file()
    assert 'data-report-id="2026-W30"' in (site / "index.html").read_text(encoding="utf-8")
    assert 'data-report-id="2026-W29"' in (site / "zh-CN/index.html").read_text(encoding="utf-8")
    assert 'hreflang="zh-CN"' not in (site / "en/reports/2026-W30/index.html").read_text(encoding="utf-8")
    validator = load_script("validate_pages")
    monkeypatch.syspath_prepend(str(public_site.ROOT / ".github/scripts"))
    monkeypatch.setattr("sys.argv", ["validate_pages", str(site)])
    assert validator.main() == 0


@pytest.mark.parametrize("declared, present", [(["en", "zh-CN"], ["en"]), (["en"], ["en", "zh-CN"]), (["zh-CN"], ["zh-CN"]), (["en", "en"], ["en"])])
def test_public_site_rejects_mismatched_language_declarations(tmp_path, declared, present):
    payload = public_report([public_event()])
    payload["publication"]["locales"] = declared
    row = payload["items"][0]
    row["localized"] = {locale: row["localized"][locale] for locale in present}
    path = tmp_path / "report.json"
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="local"):
        public_site.load_public_report(path, "2026-W30")


def test_english_only_archive_does_not_claim_a_chinese_report(tmp_path):
    payload = public_report([public_event()])
    payload["publication"]["locales"] = ["en"]
    payload["items"][0]["localized"].pop("zh-CN")
    path = tmp_path / "report.json"
    path.write_text(json.dumps(payload))
    report = public_site.load_public_report(path, "2026-W30")
    _, chinese = public_site.landing_page("zh-CN", [report], tmp_path)
    assert 'data-report-state="empty"' in chinese
    assert 'data-event-id=' not in chinese
    with pytest.raises(ValueError, match="no zh-CN edition"):
        public_site.report_page(report, [report], "zh-CN", tmp_path)
