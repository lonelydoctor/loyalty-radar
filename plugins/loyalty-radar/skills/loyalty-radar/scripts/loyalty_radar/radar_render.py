"""Portable, offline-readable event cards and a local changes feed."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from .discovery import public_url, topics
from .radar import SCHEMA

CSS = '''
:root{font-family:system-ui,-apple-system,sans-serif;color:#22282b;background:#f5f6f7;letter-spacing:0;color-scheme:light}
*{box-sizing:border-box}body{margin:0}header,main,footer{max-width:1280px;margin:auto;padding:24px}header{display:flex;gap:14px;align-items:center;border-bottom:1px solid #cdd2d5}header img{width:44px;height:44px}h1{font-size:24px;margin:0}h2{font-size:19px;margin:0 0 12px}p{line-height:1.5}header p{margin:4px 0 0;color:#56616a;font-size:14px}a{color:#125d79;overflow-wrap:anywhere}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #875a16;outline-offset:3px}
.scope{margin:0 0 8px;font-weight:600;overflow-wrap:anywhere}.meta{color:#56616a;font-size:13px}.summary{display:flex;gap:22px;flex-wrap:wrap;padding:14px 0;border-bottom:1px solid #cdd2d5}.summary strong{font-size:20px;color:#21613f}.downloads{display:flex;gap:20px;flex-wrap:wrap;margin:16px 0}.filters{display:grid;grid-template-columns:minmax(180px,2fr) 1fr 1fr auto;gap:12px;margin:24px 0 12px;align-items:end}label{min-width:0;font-size:13px}label span{display:block;margin-bottom:6px}input,select,button{font:inherit;min-height:44px;border:1px solid #aeb7bc;background:white;padding:9px;color:#22282b;border-radius:4px;width:100%;min-width:0}button{cursor:pointer;font-weight:600;width:auto}#result-count{font-size:13px;color:#56616a}.events{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.event{background:white;border:1px solid #ccd3d6;border-top:3px solid #71858c;border-radius:5px;padding:20px;min-width:0;scroll-margin-top:12px}.event[data-change="new"]{border-top-color:#2c7852}.event[data-change="updated"]{border-top-color:#9a6819}.event[data-status="withdrawn"]{border-top-color:#a0424c}.event[data-kind="discovery"]{border-top-color:#80878c}.badges{font-size:12px;color:#56616a;display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}.badges b{color:#21613f}.event[data-status="withdrawn"] .badges b{color:#a0424c}.event h2{font-size:18px;line-height:1.4;overflow-wrap:anywhere}.event p{font-size:14px;margin:10px 0;overflow-wrap:anywhere}.event .relevance{color:#56616a}.next{border-left:3px solid #bed2c5;padding-left:12px}.event details{border-top:1px solid #e0e3e5;padding-top:12px;margin-top:15px;font-size:13px}.event summary{cursor:pointer;min-height:32px}.event ul{padding-left:18px}.event li{margin:9px 0;overflow-wrap:anywhere}.event time{font-size:12px;color:#56616a}.event .conditions{font-size:12px;color:#56616a}.coverage{margin-top:32px;padding-top:20px;border-top:1px solid #cdd2d5}.coverage table{border-collapse:collapse;width:100%;font-size:13px;table-layout:fixed}.coverage td,.coverage th{text-align:left;padding:9px;border-bottom:1px solid #dce0e2;overflow-wrap:anywhere}.coverage th:first-child{width:60%}.notice{color:#79551d;background:#fff4d8;padding:12px;border-left:3px solid #b68029;font-size:14px}footer{color:#56616a;font-size:12px}[hidden]{display:none!important}
@media(max-width:760px){header,main,footer{padding:18px}.events{grid-template-columns:minmax(0,1fr)}.filters{grid-template-columns:minmax(0,1fr)}button{width:100%}.event{padding:17px}.summary{gap:14px}}
'''

JS = '''
(() => {
  const form=document.querySelector('.filters'), search=document.querySelector('#search'), topic=document.querySelector('#topic'), change=document.querySelector('#change');
  const cards=[...document.querySelectorAll('.event')], count=document.querySelector('#result-count'), empty=document.querySelector('#no-matches');
  const apply=()=>{const words=search.value.toLowerCase().trim().split(/\\s+/).filter(Boolean);let visible=0;cards.forEach(card=>{card.hidden=Boolean(!words.every(word=>card.dataset.search.includes(word))||(topic.value&&card.dataset.topic!==topic.value)||(change.value==='changes'?card.dataset.change==='unchanged':change.value&&card.dataset.change!==change.value));if(!card.hidden)visible++;});count.textContent=`${visible} of ${cards.length} events`;empty.hidden=visible!==0;};
  form.addEventListener('submit',event=>event.preventDefault());form.addEventListener('reset',event=>{event.preventDefault();search.value='';topic.value='';change.value='';apply();search.focus();});search.addEventListener('input',apply);topic.addEventListener('change',apply);change.addEventListener('change',apply);form.hidden=false;apply();
})();
'''


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def display_time(value: str, precision: str = 'timestamp') -> str:
    if precision == 'date':
        return value[:10] + ' (date only)'
    return dt.datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(dt.UTC).strftime('%Y-%m-%d %H:%M UTC')


def render_card(card: dict[str, Any]) -> str:
    kinds = {'official': 'Official source', 'community': 'Community report', 'editorial': 'Publisher report', 'discovery': 'Search lead only'}
    evidence = ''.join(f'<li><a href="{esc(source["url"])}" rel="noopener noreferrer">{esc(source["name"])}</a><br><time>{esc(display_time(source["published_at"], source.get("published_precision", "timestamp")))}</time> · {esc(kinds[source["kind"]])}</li>' for source in card['sources'])
    search = ' '.join([card['title'], card['summary'], *card['interests'], card['topic_label']]).lower()
    observation = 'Observed this run' if card['observed_this_run'] else 'Retained from an earlier scan'
    status = '<span>Withdrawn</span>' if card['status'] == 'withdrawn' else ''
    return f'''<article class="event" id="event-{esc(card['event_id'])}" data-change="{esc(card['change'])}" data-status="{esc(card['status'])}" data-kind="{esc(card['source_kind'])}" data-topic="{esc(card['topic'])}" data-search="{esc(search)}">
<div class="badges"><b>{esc(card['change'].title())}</b>{status}<span>{esc(kinds[card['source_kind']])}</span><span>{esc(card['topic_label'])}</span></div>
<h2><a href="{esc(card['sources'][0]['url'])}" rel="noopener noreferrer">{esc(card['title'])}</a></h2>
<p class="relevance">{esc(card['why_relevant'])}</p><p>{esc(card['summary'])}</p>
<p class="next">{esc(card['next_step'])}</p><p class="conditions">{esc(card['conditions'])}</p>
<time datetime="{esc(card['published_at'])}">Latest source published {esc(display_time(card['published_at'], card.get('published_precision', 'timestamp')))}</time><p class="meta">{observation} · Last seen {esc(display_time(card['last_seen_at']))}</p>
<details><summary>{len(card['sources'])} source link(s)</summary><ul>{evidence}</ul></details></article>'''


def atom_feed(report: dict[str, Any]) -> str:
    namespace = 'http://www.w3.org/2005/Atom'
    ET.register_namespace('', namespace)
    def node(parent: Any, name: str, value: str) -> Any:
        child = ET.SubElement(parent, '{' + namespace + '}' + name)
        child.text = value
        return child
    feed = ET.Element('{' + namespace + '}feed')
    node(feed, 'id', 'urn:loyalty-radar:watch:' + report['watchlist']['watch_id'])
    node(feed, 'title', 'Loyalty Radar changes')
    history = report['notification_history']
    node(feed, 'updated', max((item['created_at'] for item in history), default=report['generated_at']))
    author = ET.SubElement(feed, '{' + namespace + '}author')
    node(author, 'name', 'Loyalty Radar')
    for item in history:
        entry = ET.SubElement(feed, '{' + namespace + '}entry')
        node(entry, 'id', 'urn:loyalty-radar:notification:' + item['id'])
        node(entry, 'title', f"{item['change'].title()}: {item['title']}")
        node(entry, 'updated', item['created_at'])
        node(entry, 'summary', item['next_step'])
        ET.SubElement(entry, '{' + namespace + '}link', {'href': item['url'], 'rel': 'alternate'})
    return ET.tostring(feed, encoding='unicode', xml_declaration=True)


def render_report(report: dict[str, Any], directory: Path) -> Path:
    if not isinstance(report, dict) or report.get('schema') != SCHEMA:
        raise ValueError('Unsupported radar report schema')
    # Reopened reports are an input boundary too, not just outputs from our collector.
    for card in report['cards']:
        if not card.get('sources'):
            raise ValueError('Each event requires source links')
        for source in card['sources']:
            public_url(source.get('url'))
    for item in report['notification_history']:
        public_url(item.get('url'))
    directory.mkdir(parents=True, exist_ok=True)
    cards = report['cards']
    interests = ', '.join(e['name'] for e in report['watchlist']['interests'])
    all_topics = topics()
    options = ''.join(f'<option value="{esc(key)}">{esc(all_topics[key]["label"])}</option>' for key in report['watchlist']['topics'])
    coverage = ''.join(f'<tr><td>{esc(row["id"])}</td><td>{esc(row["status"])}</td><td>{esc(row["items"])}</td></tr>' for row in report['collection_health'])
    failed = sum(row['status'] == 'failed' for row in report['collection_health'])
    notice = f'<p class="notice">{failed} collection request(s) failed. Retained events are not fresh confirmations.</p>' if failed else ''
    logo = base64.b64encode(Path(__file__).with_name('radar-icon.png').read_bytes()).decode('ascii')
    content = ''.join(render_card(card) for card in cards) or '<p>No dated, relevant evidence is available in this window.</p>'
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Loyalty Radar · {esc(interests)}</title><style>{CSS}</style></head>
<body><header><img src="data:image/png;base64,{logo}" alt=""><div><h1>Loyalty Radar</h1><p>Interest-led travel intelligence</p></div></header><main>
<p class="scope">{esc(interests)}</p><p class="meta">As of {esc(display_time(report['generated_at']))} · {esc(report['watchlist']['days'])}-day evidence window · Not live inventory</p>{notice}
<section class="summary"><span><strong>{len(report['notifications'])}</strong> new change notifications</span><span><strong>{len(cards)}</strong> events</span><span><strong>{esc(report['accepted_evidence'])}</strong> relevant observations this run</span></section>
<nav class="downloads" aria-label="Report downloads"><a href="report.md">Markdown</a><a href="changes.json" download>Change notifications</a><a href="notifications.atom">Atom feed</a><a href="search-plan.json">Search plan</a></nav>
<form class="filters" hidden><label><span>Search events</span><input id="search" type="search"></label><label><span>Topic</span><select id="topic"><option value="">All topics</option>{options}</select></label><label><span>Changes</span><select id="change"><option value="">All events</option><option value="changes">Changes only</option><option value="new">New</option><option value="updated">Updated</option><option value="withdrawn">Withdrawn</option><option value="unchanged">Unchanged</option></select></label><button type="reset">Reset</button></form>
<p id="result-count" role="status" aria-live="polite">{len(cards)} events</p><p id="no-matches" hidden>No events match this view.</p><section class="events">{content}</section>
<section class="coverage"><h2>Collection coverage</h2><p class="meta">Search results are discovery leads, not verified original documents. Missing articles do not imply a withdrawn offer.</p><table><thead><tr><th>Query or source</th><th>Status</th><th>Rows</th></tr></thead><tbody>{coverage}</tbody></table><p class="meta">{len(report['rejected'])} row(s) rejected for invalid URL, date or language.</p></section>
</main><footer>Source-linked observations. Notifications are saved locally; no email or push message has been sent.</footer><script>{JS}</script></body></html>'''
    path = directory / 'index.html'
    path.write_text(page, encoding='utf-8')
    lines = ['# Loyalty Radar', '', interests, '', 'As of ' + report['generated_at'], '']
    for card in cards:
        lines.extend([f"## {card['change'].title()}: {card['title']}", '', card['summary'], '', card['why_relevant'],
                      card['next_step'], card['conditions'], '', *[f"- {source['name']}: <{source['url']}> · {source['published_at']}" for source in card['sources']], ''])
    (directory / 'report.md').write_text('\n'.join(lines), encoding='utf-8')
    (directory / 'changes.json').write_text(json.dumps(dict(schema='loyalty-radar.notifications/v1', delivery='local_outbox', items=report['notifications']), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (directory / 'notifications.atom').write_text(atom_feed(report), encoding='utf-8')
    (directory / 'search-plan.json').write_text(json.dumps(report['search_plan'], ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return path
