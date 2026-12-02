"""Interest-led search plans and dated evidence, independent of translation services."""

from __future__ import annotations

import datetime as dt
import hashlib
import ipaddress
import json
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlsplit

import yaml

from .engine import canonical_event_url, clean_text, http_get, parse_datetime, parse_rss_feed
from .paths import REFERENCES_DIR
from .sources import combine_packs

COMMUNITIES = ('flyertalk.com', 'reddit.com', 'headforpoints.com')
ACQUISITIONS = {'rss', 'host-read', 'search-index'}


def topics() -> dict[str, dict[str, Any]]:
    return yaml.safe_load((REFERENCES_DIR / 'radar-topics.yaml').read_text(encoding='utf-8'))['topics']


def entities() -> list[dict[str, Any]]:
    return yaml.safe_load((REFERENCES_DIR / 'radar-entities.yaml').read_text(encoding='utf-8'))['entities']


def make_watchlist(interests: list[str], selected_topics: list[str] | None = None, days: int = 14) -> dict[str, Any]:
    catalog = topics()
    chosen = sorted(set(selected_topics or catalog))
    if not chosen or set(chosen) - catalog.keys():
        raise ValueError('Choose known radar topics: ' + ', '.join(catalog))
    if type(days) is not int or not 1 <= days <= 90:
        raise ValueError('Evidence window must be between 1 and 90 days')
    registry = entities()
    resolved = {}
    for raw in interests:
        if not isinstance(raw, str):
            raise ValueError('Each interest must be a name')
        name = ' '.join(raw.split())
        if not name or len(name) > 100:
            raise ValueError('Each interest must be a nonempty name of at most 100 characters')
        entity = next((e for e in registry if name.casefold() in {e['id'], e['name'].casefold(), *(a.casefold() for a in e['aliases'])}), None)
        if entity is None:
            entity = dict(id='custom-' + hashlib.sha256(name.casefold().encode()).hexdigest()[:12], name=name,
                          type='custom', aliases=[name], official_domains=[])
        resolved[entity['id']] = entity
    if not 1 <= len(resolved) <= 8:
        raise ValueError('Choose 1 to 8 interests per watchlist; use separate watchlists for larger groups')
    identity = json.dumps([sorted(resolved), chosen], separators=(',', ':'))
    return dict(schema='loyalty-radar.watchlist/v1', watch_id=hashlib.sha256(identity.encode()).hexdigest()[:16],
                interests=sorted(resolved.values(), key=lambda e: e['id']), topics=chosen, days=days)


def read_watchlist(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema') != 'loyalty-radar.watchlist/v1':
        raise ValueError('Unsupported watchlist schema')
    return make_watchlist([entry['name'] for entry in data['interests']], data['topics'], data['days'])


def search_plan(watch: dict[str, Any], now: dt.datetime) -> list[dict[str, Any]]:
    topic_config = topics()
    terms = list(dict.fromkeys(term for topic in watch['topics'] for term in topic_config[topic]['terms'][:2]))
    query_terms = '(' + ' OR '.join(json.dumps(term) for term in terms) + ')'
    plan = []
    for lane in ('official', 'community', 'web'):
        for entity in watch['interests']:
            names = '(' + ' OR '.join(json.dumps(name) for name in entity['aliases'][:3]) + ')'
            domains = entity['official_domains'] if lane == 'official' else COMMUNITIES if lane == 'community' else []
            # Unknown entities still get an official-source discovery query, without inventing a domain.
            constraint = '(' + ' OR '.join('site:' + domain for domain in domains) + ')' if domains else ('official terms announcement' if lane == 'official' else '')
            query = ' '.join(filter(None, (names, query_terms, constraint)))
            query_id = hashlib.sha256(f"{entity['id']}:{lane}:{query}".encode()).hexdigest()[:16]
            plan.append(dict(query_id=query_id, interest_id=entity['id'], interest=entity['name'], lane=lane,
                             query=query, after=(now - dt.timedelta(days=watch['days'])).date().isoformat(),
                             purpose='Find the original page; a search result is only a discovery lead.'))
    return plan


def public_url(value: Any) -> str:
    if not isinstance(value, str) or len(value) > 3000:
        raise ValueError('Invalid public source URL')
    parsed = urlsplit(value)
    host = (parsed.hostname or '').lower()
    if parsed.scheme not in {'https', 'http'} or not host or parsed.username or parsed.password:
        raise ValueError('Evidence requires an HTTP(S) public source URL')
    if host in {'localhost', '0.0.0.0'} or host.endswith(('.local', '.internal', '.invalid')):
        raise ValueError('Evidence requires a public source URL')
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError('Evidence requires a public source URL')
    return canonical_event_url(value)


def matches(text: str, phrase: str) -> bool:
    return bool(re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text, re.I))


def domain_matches(host: str, domains: list[str] | tuple[str, ...]) -> bool:
    return any(host == domain or host.endswith('.' + domain) for domain in domains)


def normalize_evidence(row: dict[str, Any], watch: dict[str, Any], now: dt.datetime) -> dict[str, Any] | None:
    if not isinstance(row, dict):
        raise ValueError('Evidence must be an object')
    url = public_url(row.get('url'))
    if any(not isinstance(row.get(field, ''), str) for field in ('title', 'summary', 'published_at')):
        raise ValueError('Evidence title, summary and publication time must be strings')
    title = clean_text(str(row.get('title') or ''), max_len=350)
    summary = clean_text(str(row.get('summary') or ''), max_len=450)
    if not title:
        raise ValueError('Evidence requires a title')
    published = parse_datetime(row.get('published_at'))
    if published is None:
        raise ValueError('Evidence requires a valid publication time')
    if published > now + dt.timedelta(minutes=5) or published < now - dt.timedelta(days=watch['days']):
        raise ValueError('Publication time is outside the evidence window')
    content = title + ' ' + summary
    if len(re.findall(r'[\u3400-\u9fff]', content)) > max(2, len(content) * .15):
        raise ValueError('The English radar excludes non-English evidence; translation is optional elsewhere')
    matched = [e for e in watch['interests'] if any(matches(content, alias) for alias in e['aliases'])]
    topic_config = topics()
    # Specific topics win over broad offer vocabulary.
    ordered = ['mistake_fare', 'transfer_bonus', 'status_match', 'award_space', 'program_change', 'lounge', 'disruption', 'fare_deal', 'promotion']
    topic = next((key for key in ordered if key in watch['topics'] and any(matches(content, term) for term in topic_config[key]['terms'])), None)
    if not matched or topic is None:
        return None
    acquisition = row.get('acquisition', 'host-read')
    if acquisition not in ACQUISITIONS:
        raise ValueError('Unknown evidence acquisition method')
    host = (urlsplit(url).hostname or '').removeprefix('www.')
    if acquisition == 'search-index' or domain_matches(host, ('news.google.com',)):
        kind = 'discovery'
    elif any(domain_matches(host, e['official_domains']) for e in matched):
        kind = 'official'
    elif domain_matches(host, COMMUNITIES):
        kind = 'community'
    else:
        kind = 'editorial'
    withdrawn = bool(re.search(r'^\s*(?:[\[(]\s*)?(?:gone|expired|ended|withdrawn|closed)\s*(?:[\]):]|$)|\[[^\]]{0,30}\b(?:fare gone|offer ended|deal expired)\b[^\]]{0,20}\]', title, re.I))
    return dict(url=url, title=title, summary=summary, published_at=published.isoformat(),
                published_precision='date' if re.fullmatch(r'\d{4}-\d{2}-\d{2}', row['published_at']) else 'timestamp',
                source_name=clean_text(str(row.get('source_name') or host), max_len=100), source_host=host,
                source_kind=kind, acquisition=acquisition, interest_ids=[e['id'] for e in matched],
                interests=[e['name'] for e in matched], topic=topic, status='withdrawn' if withdrawn else 'reported',
                has_original=kind != 'discovery', last_seen_at=now.isoformat())


def collect(watch: dict[str, Any], now: dt.datetime, *, max_queries: int = 24, max_feeds: int = 8,
            fetch: Any = http_get) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    plan = search_plan(watch, now)
    rows, health = [], []
    for index, query in enumerate(plan):
        if index >= max_queries:
            health.append(dict(id=query['query_id'], kind=query['lane'], status='not_run', items=0))
            continue
        url = 'https://news.google.com/rss/search?' + urlencode(dict(q=f"{query['query']} when:{watch['days']}d", hl='en-US', gl='US', ceid='US:en'))
        try:
            items = parse_rss_feed(fetch(url, timeout=15), {}, 15)
            for item in items:
                item.update(acquisition='search-index', source_name='Google News discovery')
            rows.extend(items)
            health.append(dict(id=query['query_id'], kind=query['lane'], status='ok', items=len(items)))
        except Exception as exc:
            health.append(dict(id=query['query_id'], kind=query['lane'], status='failed', items=0, error=type(exc).__name__))
        if index + 1 < min(max_queries, len(plan)):
            time.sleep(.25)
    sources, _ = combine_packs(['core'])
    feeds = [s for s in sources if s.get('enabled', True) and s.get('language') == 'en' and s.get('fetch_method') == 'rss']
    feeds.sort(key=lambda source: (source.get('priority') != 'P0', source['id']))
    for source in feeds[:max_feeds]:
        try:
            items = parse_rss_feed(fetch(source['url'], timeout=15), source, 25)
            for item in items:
                item.update(acquisition='rss', source_name=source['name'])
            rows.extend(items)
            health.append(dict(id=source['id'], kind='publisher_rss', status='ok', items=len(items)))
        except Exception as exc:
            health.append(dict(id=source['id'], kind='publisher_rss', status='failed', items=0, error=type(exc).__name__))
    health.extend(dict(id=source['id'], kind='publisher_rss', status='not_run', items=0) for source in feeds[max_feeds:])
    return rows, health, plan
