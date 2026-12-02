"""Outreach follows the audited report's languages, never inventing translations."""

from __future__ import annotations

import copy
import json

import pytest
from test_growth_automation import outreach, public_report


def english_report():
    report = public_report()
    report["publication"]["locales"] = ["en"]
    for item in report["items"]:
        item["localized"].pop("zh-CN")
    return report


def test_english_report_produces_only_english_drafts():
    report = english_report()
    drafts = outreach.build_drafts(report, "2026-W30")
    assert set(drafts) == {"announcement.md", "hn.md", "flyertalk.md", "social-en.md", "review-summary.md"}
    assert "Chase transfer bonus" in drafts["announcement.md"]
    assert "- Locales: en" in drafts["review-summary.md"]
    assert "bilingual public-policy" not in drafts["hn.md"]
    assert drafts == outreach.build_drafts(report, "2026-W30")


def test_historical_bilingual_drafts_remain_available():
    drafts = outreach.build_drafts(public_report(), "2026-W30")
    assert {"v2ex.md", "flyert.md", "social-zh-CN.md"} <= drafts.keys()
    assert "Chase 转点奖励" in drafts["social-zh-CN.md"]
    assert "- Locales: en, zh-CN" in drafts["review-summary.md"]


@pytest.mark.parametrize("locales", [[], ["zh-CN"], ["en", "fr"], ["en", "en"], "en", ["en", {}]])
def test_invalid_locale_declarations_are_rejected(locales):
    report = english_report()
    report["publication"]["locales"] = locales
    with pytest.raises(ValueError, match="locales"):
        outreach.validate_public_report(report)


@pytest.mark.parametrize("field", ["title", "summary", "why_it_matters"])
def test_every_declared_language_requires_complete_visible_text(field):
    report = english_report()
    report["items"][0]["localized"]["en"][field] = ""
    with pytest.raises(ValueError, match="localized.en"):
        outreach.validate_public_report(report)
    report = public_report()
    report["items"][0]["localized"]["zh-CN"][field] = ""
    with pytest.raises(ValueError, match="localized.zh-CN"):
        outreach.validate_public_report(report)


def test_undeclared_translation_is_not_silently_published():
    report = public_report()
    report["publication"]["locales"] = ["en"]
    with pytest.raises(ValueError, match="locales"):
        outreach.validate_public_report(report)


def test_reused_output_removes_only_stale_generated_locale_files(tmp_path):
    outreach.write_drafts(public_report(), "2026-W30", tmp_path)
    note = tmp_path / "maintainer-notes.md"
    note.write_text("Keep this note")
    outreach.write_drafts(english_report(), "2026-W31", tmp_path)
    assert not (tmp_path / "social-zh-CN.md").exists()
    assert not (tmp_path / "v2ex.md").exists()
    assert not (tmp_path / "flyert.md").exists()
    assert note.read_text(encoding="utf-8") == "Keep this note"
    assert "2026-W31" in (tmp_path / "announcement.md").read_text(encoding="utf-8")


def test_english_outreach_retains_public_data_boundaries():
    for field, value in [("original", {"title": "private"}), ("url", "javascript:alert(1)")]:
        report = copy.deepcopy(english_report())
        if field == "url":
            report["items"][0]["source_refs"][0]["url"] = value
        else:
            report["items"][0][field] = value
        with pytest.raises(ValueError):
            outreach.validate_public_report(report)


def test_empty_english_report_never_fabricates_findings():
    report = english_report()
    report["items"] = []
    report["publication"]["event_count"] = 0
    drafts = outreach.build_drafts(report, "2026-W30")
    assert "No event met the publication gate" in drafts["announcement.md"]
    assert "social-zh-CN.md" not in drafts


def test_workflow_cli_accepts_english_without_network(tmp_path, monkeypatch):
    source = tmp_path / "public.json"
    source.write_text(json.dumps(english_report()))
    output = tmp_path / "drafts"
    monkeypatch.setattr("sys.argv", ["generate_outreach", "--input", str(source), "--output-dir", str(output), "--week", "2026-W30"])
    monkeypatch.setattr(outreach.urllib.request, "urlopen", lambda *_args, **_kwargs: pytest.fail("Unexpected publication request"))
    assert outreach.main() == 0
    assert {path.name for path in output.iterdir()} == {"announcement.md", "hn.md", "flyertalk.md", "social-en.md", "review-summary.md"}
