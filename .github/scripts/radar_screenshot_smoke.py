#!/usr/bin/env python3
"""Exercise portable radar cards on desktop/mobile, with and without JavaScript."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plugins/loyalty-radar/skills/loyalty-radar/scripts'))

from loyalty_radar.discovery import make_watchlist  # noqa: E402
from loyalty_radar.engine import chrome_executable_path  # noqa: E402
from loyalty_radar.radar import build_radar  # noqa: E402
from loyalty_radar.radar_render import render_report  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    parser.add_argument('--output', type=Path, default=Path('test-results/screenshots/radar'))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = []
    with tempfile.TemporaryDirectory(prefix='radar-gui-') as directory:
        temporary = Path(directory)
        if args.report:
            report = json.loads(args.report.read_text())
        else:
            now = dt.datetime(2026, 12, 2, tzinfo=dt.UTC)
            rows = [dict(title='Hyatt double points promotion', summary='Fixture-only browser acceptance data.',
                         url='https://www.hyatt.com/offers/fixture', published_at='2026-12-01T12:00:00Z'),
                    dict(title='[Ended] Hyatt award availability', summary='Fixture-only withdrawn availability report.',
                         url='https://www.flyertalk.com/forum/fixture', published_at='2026-12-01T13:00:00Z')]
            report = build_radar(rows, make_watchlist(['Hyatt']), temporary / 'state.db', now)
        assert report['cards'], 'Use a nonempty report to test the card journey'
        page_path = render_report(report, temporary / 'page')
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=chrome_executable_path(), headless=True)
            errors = []
            for width, height in ((1440, 1100), (390, 844), (320, 740)):
                page = browser.new_page(viewport=dict(width=width, height=height))
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(page_path.as_uri())
                page.locator('.filters').wait_for(state='visible')
                assert page.locator('.event:visible').count() == len(report['cards'])
                layout = page.evaluate('''() => {
                  const visible = e => e.getBoundingClientRect().width > 0;
                  const clipped = [...document.querySelectorAll('h1,h2,p,button,label,input,select')]
                    .filter(visible).filter(e => e.scrollWidth > e.clientWidth + 2)
                    .map(e => e.tagName + ':' + e.textContent.slice(0,80));
                  const cards = [...document.querySelectorAll('.event')].map(e => e.getBoundingClientRect());
                  const overlaps = cards.some((a,i) => cards.slice(i+1).some(b => Math.min(a.right,b.right)-Math.max(a.left,b.left)>2 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>2));
                  return {overflow:document.documentElement.scrollWidth-innerWidth,clipped,overlaps,asset:document.querySelector('header img').naturalWidth};
                }''')
                assert layout['overflow'] <= 1 and not layout['clipped'] and not layout['overlaps'], layout
                assert layout['asset'] > 0
                screenshot = args.output / f'radar-{width}.png'
                page.screenshot(path=str(screenshot), full_page=True)
                with Image.open(screenshot) as image:
                    assert sum(ImageStat.Stat(image.convert('RGB')).stddev) > 15
                page.locator('#search').fill('unmatched-query-987xyz')
                assert page.locator('.event:visible').count() == 0
                assert page.locator('#no-matches').is_visible()
                page.locator('button[type=reset]').click()
                assert page.locator('.event:visible').count() == len(report['cards'])
                first_topic = report['cards'][0]['topic']
                page.locator('#topic').select_option(first_topic)
                assert page.locator('.event:visible').count() == sum(c['topic'] == first_topic for c in report['cards'])
                page.locator('button[type=reset]').click()
                page.locator('#change').select_option('changes')
                assert page.locator('.event:visible').count() == sum(c['change'] != 'unchanged' for c in report['cards'])
                page.locator('button[type=reset]').click()
                page.locator('.event summary').first.focus()
                page.keyboard.press('Enter')
                assert page.locator('.event details').first.get_attribute('open') is not None
                assert page.locator('.event details a').first.get_attribute('href').startswith('http')
                for filename in ('report.md', 'changes.json', 'notifications.atom', 'search-plan.json'):
                    assert (page_path.parent / filename).stat().st_size > 0
                evidence.append(dict(width=width, height=height, **layout, filters='passed', keyboard='passed'))
                page.close()
            context = browser.new_context(java_script_enabled=False, viewport=dict(width=390, height=844))
            page = context.new_page()
            page.goto(page_path.as_uri())
            assert page.locator('.event:visible').count() == len(report['cards'])
            assert not page.locator('.filters').is_visible()
            evidence.append(dict(javascript=False, readable=True))
            context.close()
            assert not errors, errors
            browser.close()
    (args.output / 'radar-validation.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
