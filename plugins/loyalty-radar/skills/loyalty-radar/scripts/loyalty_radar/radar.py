"""Durable, interest-scoped event history and local notification outbox."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

from .discovery import normalize_evidence, topics
from .engine import IntelItem, event_tokens, extract_metric_snippets, items_represent_same_event

SCHEMA = 'loyalty-radar.radar/v1'
SOURCE_ORDER = {'official': 0, 'community': 1, 'editorial': 2, 'discovery': 3}


def _item(row: dict[str, Any]) -> IntelItem:
    return IntelItem(
        source=row['source_name'], source_id=row['source_host'], source_type='rss', priority='P1',
        program=row['interest_ids'], card_family=[], topic_type=row['topic'], title=row['title'],
        url=row['url'], published_at=row['published_at'], summary=row['summary'], why_it_matters='',
        confidence_label='', risk_label='', score=0, vertical=[], ecosystem_signal_type=[],
        stakeholders=[], consumer_impact='', impact_horizon='', action_label='',
        metric_snippets=extract_metric_snippets(row['title']), future_event_dates=[], raw_tags=[],
    )


def _same_event(left: dict[str, Any], right: dict[str, Any]) -> bool:
    if left['url'] == right['url']:
        return True
    if left['topic'] != right['topic'] or not set(left['interest_ids']) & set(right['interest_ids']):
        return False
    left_tokens, right_tokens = event_tokens(left['title']), event_tokens(right['title'])
    union = left_tokens | right_tokens
    if not union or len(left_tokens & right_tokens) / len(union) < .45:
        return False
    if abs((dt.datetime.fromisoformat(left['published_at']) - dt.datetime.fromisoformat(right['published_at'])).days) > 7:
        return False
    return items_represent_same_event(_item(left), _item(right))


def _card(event_id: str, rows: list[dict[str, Any]], current_urls: set[str]) -> dict[str, Any]:
    most_recent = max(row['published_at'] for row in rows)
    withdrawn = any(row['status'] == 'withdrawn' for row in rows)
    candidates = [row for row in rows if row['status'] == 'withdrawn'] if withdrawn else rows
    representative = sorted(candidates, key=lambda row: (SOURCE_ORDER[row['source_kind']], -dt.datetime.fromisoformat(row['published_at']).timestamp(), row['url']))[0]
    topic_config = topics()[representative['topic']]
    interests = sorted({name for row in rows for name in row['interests']})
    sources = [dict(url=row['url'], name=row['source_name'], kind=row['source_kind'],
                    acquisition=row['acquisition'], published_at=row['published_at'], published_precision=row.get('published_precision', 'timestamp'))
               for row in sorted(rows, key=lambda row: (row['url'] != representative['url'], SOURCE_ORDER[row['source_kind']], row['url']))]
    next_step = 'A withdrawal has been reported. Do not treat the earlier offer as available.' if withdrawn else topic_config['next_step']
    if representative['source_kind'] == 'discovery' and not withdrawn:
        next_step = 'Open and read the original publication. This search lead has not been checked against the original page.'
    return dict(event_id=event_id, title=representative['title'], summary=representative['summary'],
                topic=representative['topic'], topic_label=topic_config['label'], interests=interests,
                source_kind=representative['source_kind'], status='withdrawn' if withdrawn else 'reported',
                published_at=most_recent, last_seen_at=max(row['last_seen_at'] for row in rows),
                published_precision=next(row.get('published_precision', 'timestamp') for row in rows if row['published_at'] == most_recent),
                observed_this_run=bool(current_urls & {row['url'] for row in rows}),
                why_relevant='Matches your watchlist: ' + ', '.join(interests) + '.', next_step=next_step,
                conditions='Eligibility, live availability and deadlines have not been independently verified.',
                sources=sources)


def _digest(card: dict[str, Any]) -> str:
    material = {key: value for key, value in card.items() if key not in {'last_seen_at', 'observed_this_run', 'first_seen_at', 'change', 'sources', 'published_at'}}
    return hashlib.sha256(json.dumps(material, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def build_radar(rows: list[dict[str, Any]], watch: dict[str, Any], state_path: Path,
                now: dt.datetime, *, health: list[dict[str, Any]] | None = None,
                plan: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    accepted, rejected = {}, []
    for index, raw in enumerate(rows):
        try:
            item = normalize_evidence(raw, watch, now)
        except (ValueError, TypeError) as exc:
            rejected.append(dict(row=index + 1, reason=str(exc)))
            continue
        if item:
            existing = accepted.get(item['url'])
            if existing is None or (item['published_at'], item['acquisition'] == 'host-read') >= (existing['published_at'], existing['acquisition'] == 'host-read'):
                accepted[item['url']] = item
    state_path.parent.mkdir(parents=True, exist_ok=True)
    scope = watch['watch_id']
    stamp = now.isoformat()
    cutoff = (now - dt.timedelta(days=watch['days'])).isoformat()
    with sqlite3.connect(state_path, timeout=30) as db:
        version = db.execute('PRAGMA user_version').fetchone()[0]
        if version not in (0, 1):
            raise ValueError('Unsupported radar state version; the existing database was not changed')
        db.executescript('''
            CREATE TABLE IF NOT EXISTS evidence(scope TEXT, url TEXT, payload TEXT NOT NULL, PRIMARY KEY(scope,url));
            CREATE TABLE IF NOT EXISTS links(scope TEXT, url TEXT, event_id TEXT NOT NULL, PRIMARY KEY(scope,url));
            CREATE TABLE IF NOT EXISTS events(scope TEXT, event_id TEXT, digest TEXT NOT NULL, payload TEXT NOT NULL,
                                            first_seen TEXT NOT NULL, PRIMARY KEY(scope,event_id));
            CREATE TABLE IF NOT EXISTS notifications(scope TEXT, id TEXT, created_at TEXT NOT NULL, payload TEXT NOT NULL,
                                                   PRIMARY KEY(scope,id));
            PRAGMA user_version = 1;
        ''')
        db.execute('BEGIN IMMEDIATE')
        observed_urls = set()
        for item in accepted.values():
            previous = db.execute('SELECT payload FROM evidence WHERE scope=? AND url=?', (scope, item['url'])).fetchone()
            if previous:
                old = json.loads(previous[0])
                # A stale search/feed response must not overwrite a newer withdrawal.
                if old['published_at'] > item['published_at']:
                    continue
                if old['acquisition'] != 'search-index' and item['acquisition'] == 'search-index':
                    continue
                if old['acquisition'] == 'host-read' and item['acquisition'] == 'rss' and old['published_at'] == item['published_at']:
                    old['last_seen_at'] = stamp
                    item = old
            db.execute('INSERT OR REPLACE INTO evidence VALUES(?,?,?)', (scope, item['url'], json.dumps(item, ensure_ascii=False)))
            observed_urls.add(item['url'])
        stored = [json.loads(row[0]) for row in db.execute('SELECT payload FROM evidence WHERE scope=?', (scope,))]
        stored = [row for row in stored if row['published_at'] >= cutoff]
        links = dict(db.execute('SELECT url,event_id FROM links WHERE scope=?', (scope,)))
        groups: dict[str, list[dict[str, Any]]] = {}
        pending = []
        for row in sorted(stored, key=lambda row: (row['published_at'], row['url'])):
            if row['url'] in links:
                groups.setdefault(links[row['url']], []).append(row)
            else:
                pending.append(row)
        for row in pending:
            event_id = next((key for key, members in groups.items() if all(_same_event(row, member) for member in members)), None)
            if event_id is None:
                event_id = hashlib.sha256(('event:' + row['url']).encode()).hexdigest()[:20]
            groups.setdefault(event_id, []).append(row)
            db.execute('INSERT INTO links VALUES(?,?,?)', (scope, row['url'], event_id))
        cards, notifications = [], []
        for event_id, members in groups.items():
            card = _card(event_id, members, observed_urls)
            digest = _digest(card)
            previous = db.execute('SELECT digest,first_seen FROM events WHERE scope=? AND event_id=?', (scope, event_id)).fetchone()
            changed = previous is None or previous[0] != digest
            card['change'] = ('withdrawn' if card['status'] == 'withdrawn' else 'new' if previous is None else 'updated') if changed else 'unchanged'
            card['first_seen_at'] = previous[1] if previous else stamp
            db.execute('INSERT OR REPLACE INTO events VALUES(?,?,?,?,?)',
                       (scope, event_id, digest, json.dumps(card, ensure_ascii=False), card['first_seen_at']))
            cards.append(card)
            if changed and card['observed_this_run'] and card['source_kind'] != 'discovery':
                notification_id = hashlib.sha256(f'{scope}:{event_id}:{digest}:{stamp}'.encode()).hexdigest()[:24]
                notification = dict(id=notification_id, event_id=event_id, change=card['change'], created_at=stamp,
                                    title=card['title'], url=card['sources'][0]['url'], topic=card['topic'],
                                    interests=card['interests'], source_kind=card['source_kind'], next_step=card['next_step'])
                db.execute('INSERT OR IGNORE INTO notifications VALUES(?,?,?,?)',
                           (scope, notification_id, stamp, json.dumps(notification, ensure_ascii=False)))
                notifications.append(notification)
        history = [json.loads(row[0]) for row in db.execute(
            'SELECT payload FROM notifications WHERE scope=? ORDER BY created_at DESC,id LIMIT 50', (scope,))]
    order = {'new': 0, 'updated': 1, 'withdrawn': 2, 'unchanged': 3}
    cards.sort(key=lambda card: (card['source_kind'] == 'discovery', card['status'] == 'withdrawn', order[card['change']], -dt.datetime.fromisoformat(card['published_at']).timestamp(), card['event_id']))
    return dict(schema=SCHEMA, generated_at=stamp, watchlist=watch, cards=cards,
                notifications=notifications, notification_history=history, rejected=rejected,
                collection_health=health or [], search_plan=plan or [],
                accepted_evidence=len(accepted), scanned_evidence=len(rows),
                notification_delivery='local_outbox', live_availability_verified=False)
