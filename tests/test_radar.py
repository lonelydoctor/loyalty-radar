import datetime as dt
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from loyalty_radar.discovery import make_watchlist, normalize_evidence, search_plan
from loyalty_radar.radar import build_radar
from loyalty_radar.radar_render import render_report

NOW = dt.datetime(2026, 12, 2, 12, tzinfo=dt.UTC)


def evidence(title='Hyatt double points promotion', url='https://www.hyatt.com/offers/double', **kwargs):
    return dict(dict(title=title, url=url, summary='Register for the Hyatt double points promotion.',
                published_at='2026-12-01T10:00:00Z', acquisition='host-read'), **kwargs)


def test_search_plan_covers_official_forum_and_web_and_custom_interests():
    watch = make_watchlist(['Hyatt', 'World of Hyatt', 'A new rewards program'], ['promotion'])
    assert len(watch['interests']) == 2
    plan = search_plan(watch, NOW)
    assert {q['lane'] for q in plan} == {'official', 'community', 'web'}
    assert any('site:hyatt.com' in q['query'] for q in plan)
    assert any('flyertalk.com' in q['query'] for q in plan)
    assert any('A new rewards program' in q['query'] for q in plan)
    assert not any('flyert.com' in q['query'] for q in plan)


def test_interest_identity_survives_reordering_and_renaming_aliases():
    a = make_watchlist(['Hyatt', 'Aeroplan'], ['promotion', 'award_space'])
    b = make_watchlist(['Air Canada Aeroplan', 'World of Hyatt'], ['award_space', 'promotion'])
    assert a['watch_id'] == b['watch_id']


def test_missing_future_stale_and_unrelated_evidence_rejected():
    watch = make_watchlist(['Hyatt'], ['promotion'])
    for row in [evidence(published_at='invalid')]:
        with pytest.raises(ValueError, match='publication'):
            normalize_evidence(row, watch, NOW)
    row = evidence('Hilton double points promotion')
    row['summary'] = 'Register for Hilton.'
    assert normalize_evidence(row, watch, NOW) is None
    for date in ('2026-12-05T10:00:00Z', '2026-01-01T10:00:00Z'):
        row = evidence()
        row['published_at'] = date
        with pytest.raises(ValueError, match='window'):
            normalize_evidence(row, watch, NOW)


def test_search_index_never_claims_original_or_official_evidence():
    watch = make_watchlist(['Hyatt'], ['promotion'])
    row = evidence(url='https://news.google.com/rss/articles/abc')
    row['source_name'] = 'Hyatt official'
    row['acquisition'] = 'search-index'
    item = normalize_evidence(row, watch, NOW)
    assert item['source_kind'] == 'discovery'
    assert item['has_original'] is False
    spoof = normalize_evidence(evidence(url='https://hyatt.com.example.org/offer'), watch, NOW)
    assert spoof['source_kind'] != 'official'


def test_new_unchanged_updated_withdrawn_and_missing_are_distinct(tmp_path):
    watch = make_watchlist(['Hyatt'], ['promotion'])
    state = tmp_path / 'radar.sqlite3'
    first = build_radar([evidence()], watch, state, NOW)
    card = first['cards'][0]
    assert card['change'] == 'new' and first['notifications']
    again = build_radar([evidence()], watch, state, NOW + dt.timedelta(hours=1))
    assert again['cards'][0]['event_id'] == card['event_id']
    assert again['cards'][0]['change'] == 'unchanged' and not again['notifications']
    updated = evidence(title='Hyatt double points promotion extended')
    changed = build_radar([updated], watch, state, NOW + dt.timedelta(hours=2))
    assert changed['cards'][0]['change'] == 'updated'
    ended = evidence(title='[Ended] Hyatt double points promotion extended')
    withdrawn = build_radar([ended], watch, state, NOW + dt.timedelta(hours=3))
    assert withdrawn['cards'][0]['change'] == 'withdrawn'
    assert withdrawn['cards'][0]['status'] == 'withdrawn'
    missing = build_radar([], watch, state, NOW + dt.timedelta(hours=4))
    assert not missing['notifications']
    assert missing['cards'][0]['status'] == 'withdrawn'
    assert missing['cards'][0]['last_seen_at'] == withdrawn['cards'][0]['last_seen_at']


def test_same_program_different_offers_do_not_collapse(tmp_path):
    watch = make_watchlist(['Hyatt'], ['promotion'])
    rows = [evidence(), evidence('Hyatt buy points with 25% bonus', 'https://hyatt.com/buy', summary='Buy Hyatt points with 25% bonus')]
    report = build_radar(rows, watch, tmp_path / 'state.db', NOW)
    assert len(report['cards']) == 2


def test_mistake_fare_is_not_a_verified_price(tmp_path):
    watch = make_watchlist(['ANA'], ['mistake_fare'])
    row = evidence('ANA mistake fare Tokyo business class', 'https://www.flyertalk.com/forum/ana/123.html')
    row['summary'] = 'A member reports an ANA error fare.'
    report = build_radar([row], watch, tmp_path / 'state.db', NOW)
    card = report['cards'][0]
    assert card['source_kind'] == 'community'
    assert 'unconfirmed' in card['next_step'].lower()
    assert card['status'] == 'reported'


def test_invalid_input_does_not_erase_history(tmp_path):
    watch = make_watchlist(['Hyatt'], ['promotion'])
    state = tmp_path / 'state.db'
    build_radar([evidence()], watch, state, NOW)
    bad = evidence(url='javascript:alert(1)')
    report = build_radar([bad], watch, state, NOW)
    assert report['rejected'] and len(report['cards']) == 1
    assert not report['notifications']


def test_date_only_and_fare_gone_markers_remain_explicit(tmp_path):
    report = build_radar([evidence(title='[PREM FARE GONE] Hyatt mistake fare', published_at='2026-12-01')],
                         make_watchlist(['Hyatt']), tmp_path / 'state.db', NOW)
    card = report['cards'][0]
    assert card['status'] == 'withdrawn'
    assert card['published_precision'] == 'date'
    assert '2026-12-01 (date only)' in render_report(report, tmp_path / 'html').read_text(encoding="utf-8")


def test_english_passthrough_does_not_require_writable_translation_cache(tmp_path, monkeypatch):
    from loyalty_radar import translation
    monkeypatch.setattr(translation, '_save_cache', lambda *_: pytest.fail('Unnecessary cache write'))
    payload = dict(items=[dict(original=dict(title='Hyatt bonus points', summary='A promotion.', why_it_matters='Check the terms.'))])
    health = translation.localize_report(payload, 'en', translation.NoneProvider(), cache_path=tmp_path / 'absent.json')
    assert health.failed == 0 and health.translated == 0


def test_reordered_inputs_stable_scopes_and_no_repost_notification(tmp_path):
    watch = make_watchlist(['Hyatt', 'Aeroplan'])
    state = tmp_path / 'state.db'
    first = build_radar([evidence()], watch, state, NOW)
    second = build_radar([evidence(url='https://example.com/hyatt-promotion'), evidence()], watch, state, NOW)
    assert len(second['cards']) == 1
    assert second['cards'][0]['event_id'] == first['cards'][0]['event_id']
    assert not second['notifications']
    reordered = make_watchlist(['Air Canada Aeroplan', 'World of Hyatt'])
    assert not build_radar([evidence()], reordered, state, NOW)['notifications']
    separate = build_radar([evidence()], make_watchlist(['Hyatt']), state, NOW)
    assert separate['notifications']


@pytest.mark.parametrize('date', [None, 123, {}, []])
def test_malformed_dates_are_rejected_per_row_not_entire_run(tmp_path, date):
    report = build_radar([evidence(published_at=date), evidence()], make_watchlist(['Hyatt']), tmp_path / 'state.db', NOW)
    assert len(report['rejected']) == 1
    assert len(report['cards']) == 1


def test_dated_original_survives_stale_feed_and_search_copy(tmp_path):
    watch = make_watchlist(['Hyatt'])
    state = tmp_path / 'state.db'
    build_radar([evidence(title='[Ended] Hyatt double points promotion')], watch, state, NOW)
    report = build_radar([evidence(acquisition='rss')], watch, state, NOW + dt.timedelta(hours=1))
    assert report['cards'][0]['status'] == 'withdrawn'
    assert not report['notifications']


def test_portable_output_links_escape_and_atom_history(tmp_path):
    report = build_radar([evidence(title='Hyatt promotion <script>alert(1)</script>')], make_watchlist(['Hyatt']), tmp_path / 'state.db', NOW)
    output = tmp_path / 'rendered'
    page = render_report(report, output).read_text(encoding="utf-8")
    assert '<script>alert(1)' not in page
    assert 'data:image/png;base64,' in page
    assert 'no email or push message has been sent' in page
    feed = ET.fromstring((output / 'notifications.atom').read_text(encoding="utf-8"))
    assert len(feed.findall('{http://www.w3.org/2005/Atom}entry')) == 1
    assert json.loads((output / 'changes.json').read_text(encoding="utf-8"))['delivery'] == 'local_outbox'
    report['cards'][0]['sources'][0]['url'] = 'javascript:alert(1)'
    with pytest.raises(ValueError, match='HTTP'):
        render_report(report, output)


def test_cli_save_plan_scan_reopen_and_repeat(tmp_path, capsys, monkeypatch):
    import loyalty_radar.radar_cli as cli
    from loyalty_radar.cli import main

    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW

    monkeypatch.setattr(cli.dt, 'datetime', Clock)
    watch = tmp_path / 'watch.json'
    state = tmp_path / 'state.db'
    incoming = tmp_path / 'evidence.json'
    out = tmp_path / 'runs'
    incoming.write_text(json.dumps(dict(schema='loyalty-radar.evidence/v1', items=[evidence()])))
    assert main(['radar', 'watch', '--interest', 'Hyatt', '--watchlist', str(watch)]) == 0
    assert main(['radar', 'plan', '--watchlist', str(watch), '--output', str(tmp_path / 'plan.json')]) == 0
    args = ['radar', 'scan', '--watchlist', str(watch), '--state', str(state), '--output-dir', str(out), '--offline', '--evidence', str(incoming)]
    assert main(args) == 0
    latest = json.loads((out / 'latest.json').read_text(encoding="utf-8"))
    report = json.loads(Path(latest['report']).read_text(encoding="utf-8"))
    assert report['notifications']
    assert main(['radar', 'render', '--input', latest['report'], '--output-dir', str(tmp_path / 'reopened')]) == 0
    assert main(args) == 0
    latest = json.loads((out / 'latest.json').read_text(encoding="utf-8"))
    report = json.loads(Path(latest['report']).read_text(encoding="utf-8"))
    assert not report['notifications']
    assert main(['radar', 'latest', '--output-dir', str(out)]) == 0
    incoming.write_text('[]')
    assert main(args) == 1
