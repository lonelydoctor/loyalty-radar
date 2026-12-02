"""Report discovery and freshness contracts without building committed site output."""

from __future__ import annotations

import json
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest
from test_growth_automation import load_script, public_event, public_report, public_site

validator = load_script("validate_pages")


class Elements(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.rows = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.rows.append((tag, dict(attrs)))

    def with_class(self, name):
        return [attrs for _, attrs in self.rows if name in (attrs.get("class") or "").split()]


def report_fixture(tmp_path):
    first = public_event(title="Chase bonus <offer>")
    first["event_id"] = "stable:chase/offer"
    second = public_event(2, "Hotel policy update")
    second.update(lane="ecosystem", priority="P2", action_label="watch")
    second["taxonomy"].update(topic_type="industry_signal", verticals=["hotel", "loyalty"])
    path = tmp_path / "report.json"
    path.write_text(json.dumps(public_report([first, second]), ensure_ascii=False), encoding="utf-8")
    return public_site.load_public_report(path, "2026-W30")


@pytest.mark.parametrize("locale", ["en", "zh-CN"])
def test_report_is_readable_without_js_and_has_accessible_filters(tmp_path, locale):
    report = report_fixture(tmp_path)
    _, text = public_site.landing_page(locale, [report], tmp_path)
    elements = Elements(text)
    events = elements.with_class("event")
    assert len(events) == 2 and all("hidden" not in row for row in events)
    assert len(elements.with_class("lane")) == 2
    form = elements.with_class("report-filters")[0]
    assert "hidden" in form
    ids = {attrs.get("id"): (tag, attrs) for tag, attrs in elements.rows}
    assert ids["report-search"][0] == "input"
    for field in ("vertical", "action", "priority"):
        assert ids[f"report-{field}"][0] == "select"
    assert ids["report-results"][1]["role"] == "status"
    assert ids["report-results"][1]["aria-live"] == "polite"
    assert "hidden" in ids["report-empty"][1]
    assert any(tag == "button" and attrs.get("type") == "reset" for tag, attrs in elements.rows)
    assert "assets/report.js" in text
    assert "Chase bonus &lt;offer&gt;" in text
    assert "v0.1.2" not in public_site.empty_report(locale, "../")
    assert "v0.2.0" in public_site.empty_report(locale, "../")


def test_event_identity_survives_reordering_and_locale(tmp_path):
    report = report_fixture(tmp_path)
    event = report.events[0]
    first = Elements(public_site.event_card(event, "en", 1)).with_class("event")[0]
    reordered = Elements(public_site.event_card(event, "zh-CN", 7)).with_class("event")[0]
    assert first["data-event-id"] == reordered["data-event-id"] == event["event_id"]
    assert first["id"] == reordered["id"]
    assert first["id"] == "event-stable%3Achase%2Foffer"


@pytest.mark.parametrize("locale, snapshot, dates", [
    ("en", "Historical snapshot", "Dates mentioned"),
    ("zh-CN", "历史快照", "提及日期"),
])
def test_freshness_is_generated_at_based_and_archive_is_not_latest(tmp_path, locale, snapshot, dates):
    report = report_fixture(tmp_path)
    _, text = public_site.report_page(report, [report], locale, tmp_path)
    banner = Elements(text).with_class("report-freshness")[0]
    assert banner["data-generated-at"] == report.generated_at.isoformat()
    assert banner["data-stale-days"] == "7"
    assert snapshot in text
    assert dates in text
    assert "2026-07-31" in text
    assert f"<p class=\"eyebrow\">{public_site.TEXT[locale]['latest']}</p>" not in text


def make_pack(tmp_path, *, source_id="example-feed", url="https://example.com/feed"):
    tmp_path.mkdir(exist_ok=True)
    (tmp_path / "example.yaml").write_text(
        f"pack:\n  id: example\n  name: Example\n  default_enabled: true\nsources:\n"
        f"- id: {source_id}\n  name: Example feed\n  priority: P1\n  fetch_method: rss\n"
        f"  url: {url}\n  region: global\n  language: en\n"
    )


@pytest.mark.parametrize("locale", ["en", "zh-CN"])
def test_catalog_accepts_actual_config_count_and_rejects_mismatch(tmp_path, locale):
    pack_dir = tmp_path / "packs"
    make_pack(pack_dir)
    packs, sources = public_site.load_source_catalog(pack_dir)
    path, text = public_site.catalog_page(locale, packs, sources, tmp_path, tmp_path / "index.html")
    path.write_text(text, encoding="utf-8")
    errors = []
    validator.validate_catalog_page(path, locale, errors, expected_source_ids={"example-feed"})
    assert errors == []
    assert 'data-catalog-count="1"' in text and "59" not in text
    path.write_text(text.replace('data-catalog-count="1"', 'data-catalog-count="2"'), encoding="utf-8")
    validator.validate_catalog_page(path, locale, errors, expected_source_ids={"example-feed"})
    assert errors


def test_catalog_still_rejects_duplicate_ids_and_unsafe_urls(tmp_path):
    make_pack(tmp_path)
    source = (tmp_path / "example.yaml").read_text(encoding="utf-8")
    (tmp_path / "example.yaml").write_text(source + source.split("sources:\n", 1)[1])
    with pytest.raises(ValueError, match="duplicate"):
        public_site.load_source_catalog(tmp_path)
    make_pack(tmp_path, url="javascript:alert(1)")
    with pytest.raises(ValueError, match="non-HTTP"):
        public_site.load_source_catalog(tmp_path)


def test_social_preview_uses_supplied_source_count(tmp_path, monkeypatch):
    captured = []

    def capture(url, *_args):
        from urllib.parse import urlparse
        from urllib.request import url2pathname
        captured.append(Path(url2pathname(urlparse(url).path)).read_text(encoding="utf-8"))

    monkeypatch.setattr(public_site, "capture_page", capture)
    public_site.render_social_preview(tmp_path / "preview.png", source_count=51)
    assert '<span class="metric">51</span>' in captured[0]
    assert "59 个来源" not in captured[0]
    assert "v0.2.0" in captured[0]


@pytest.mark.parametrize("locale", ["en", "zh-CN"])
def test_report_script_filters_clears_and_ages_without_redeployment(tmp_path, locale):
    report = report_fixture(tmp_path)
    # An ended offer can retain a future date. Neither date nor report recency
    # establishes that the offer is currently available.
    report.events[0]["localized"]["en"]["title"] = "Gone: Chase bonus <offer>"
    report.events[0]["localized"]["zh-CN"]["title"] = "已结束：Chase 奖励"
    report.events[0]["future_event_dates"] = ["2027-07-31"]
    _, text = public_site.landing_page(locale, [report], tmp_path)
    assert "2027-07-31" in text
    assert public_site.TEXT[locale]["future_dates"] in text
    assert public_site.TEXT[locale]["snapshot"] in text
    assert ("Gone: Chase bonus" if locale == "en" else "已结束：Chase 奖励") in text
    nodes = [attrs for _, attrs in Elements(text).rows]
    # Execute the shipped script with DOM-shaped nodes and a controlled browser clock.
    harness = r'''
const vm = require('node:vm');
const assert = require('node:assert/strict');
const input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const nodes = input.nodes.map(attrs => ({
  attrs, dataset: Object.fromEntries(Object.entries(attrs).filter(([k]) => k.startsWith('data-')).map(([k,v]) => [k.slice(5).replace(/-([a-z])/g, (_,c) => c.toUpperCase()), v])),
  hidden: 'hidden' in attrs, value: '', textContent: '', events: {},
  addEventListener(name, fn) { this.events[name] = fn; },
  focus() { this.focused = true; },
}));
function matches(n, s) { return s.startsWith('#') ? n.attrs.id === s.slice(1) : s.startsWith('.') ? (n.attrs.class || '').split(' ').includes(s.slice(1)) : s.startsWith('[') && s.slice(1,-1) in n.attrs; }
const get = s => nodes.find(n => matches(n,s));
const all = s => nodes.filter(n => matches(n,s));
let now = Date.parse('2026-07-25T01:27:00Z');
const timers = [];
const document = {querySelector: get, querySelectorAll: all, addEventListener() {}, hidden: false};
const window = {addEventListener() {}};
vm.runInNewContext(input.script, {document, window, Date: class extends Date { static now() { return now; } }, setInterval(fn) { timers.push(fn); }});
const visible = () => all('.event').filter(n => !n.hidden).map(n => n.dataset.eventId);
assert.equal(visible().length, 2);
assert.equal(get('.report-filters').hidden, false);
get('#report-search').value = 'CHASE <offer>';
get('#report-search').events.input();
assert.deepEqual(visible(), ['stable:chase/offer']);
get('#report-vertical').value = 'hotel';
get('#report-vertical').events.change();
assert.equal(visible().length, 0);
assert.equal(get('#report-empty').hidden, false);
get('.report-filters').events.reset({preventDefault() {}});
assert.equal(visible().length, 2);
assert.equal(get('#report-empty').hidden, true);
assert.equal(get('#report-search').focused, true);
assert.match(get('#report-results').textContent, /2/);
let prevented = false;
get('.report-filters').events.submit({preventDefault() { prevented = true; }});
assert.equal(prevented, true);
get('#report-action').value = 'Watch only';
get('#report-action').events.change();
get('#report-priority').value = 'P2';
get('#report-priority').events.change();
assert.deepEqual(visible(), ['event-2']);
get('#report-vertical').value = 'loyalty';
get('#report-vertical').events.change();
assert.deepEqual(visible(), ['event-2']);
assert.equal(get('.report-freshness').dataset.freshness, 'recent');
assert.match(get('#report-age').textContent, /availability is not verified live|可用性未经实时核验/);
now = Date.parse('2026-07-31T01:27:00Z');
timers.forEach(fn => fn());
assert.equal(get('.report-freshness').dataset.freshness, 'recent');
now += 1;
timers.forEach(fn => fn());
assert.equal(get('.report-freshness').dataset.freshness, 'stale');
now = Date.parse('2026-12-02T01:27:00Z');
timers.forEach(fn => fn());
assert.equal(get('.report-freshness').dataset.freshness, 'stale');
assert.match(get('#report-age').textContent, /131/);
assert.match(get('#report-age').textContent, /out of date|已过期/);
'''
    result = subprocess.run(["node", "-e", harness], input=json.dumps({"nodes": nodes, "script": public_site.REPORT_JS}), text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
