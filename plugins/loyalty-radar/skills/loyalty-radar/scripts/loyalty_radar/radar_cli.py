"""CLI for watchlists, host-assisted search, scans, and reopening saved cards."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import uuid
from pathlib import Path
from typing import Any

from .discovery import collect, entities, make_watchlist, read_watchlist, search_plan, topics
from .paths import config_dir, output_dir
from .radar import build_radar
from .radar_render import render_report


def _write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _watch(args: argparse.Namespace) -> dict[str, Any]:
    if getattr(args, 'interest', None):
        return make_watchlist(args.interest, args.topic, args.days if args.days is not None else 14)
    path = Path(args.watchlist) if args.watchlist else config_dir() / 'watchlist.json'
    if not path.exists():
        raise ValueError('Create a watchlist with radar watch --interest Hyatt, or pass --interest to this command')
    watch = read_watchlist(path)
    return make_watchlist([entry['name'] for entry in watch['interests']], args.topic or watch['topics'],
                          args.days if args.days is not None else watch['days'])


def command(args: argparse.Namespace) -> int:
    now = dt.datetime.now(dt.UTC)
    if args.radar_command == 'catalog':
        print(json.dumps(dict(interests=entities(), topics=topics()), ensure_ascii=False, indent=2))
        return 0
    if args.radar_command == 'render':
        source = Path(args.input)
        report = json.loads(source.read_text(encoding='utf-8'))
        print(render_report(report, Path(args.output_dir) if args.output_dir else source.parent))
        return 0
    if args.radar_command == 'latest':
        path = Path(args.output_dir) / 'latest.json'
        if not path.exists():
            raise ValueError('No saved radar run exists in this output directory')
        print(path.read_text(encoding='utf-8'))
        return 0
    watch = _watch(args)
    if args.radar_command == 'watch':
        path = Path(args.watchlist) if args.watchlist else config_dir() / 'watchlist.json'
        _write(path, watch)
        print(f"Saved {len(watch['interests'])} interests to {path}")
        return 0
    plan = search_plan(watch, now)
    if args.radar_command == 'plan':
        result = dict(watchlist=watch, queries=plan, evidence_schema='loyalty-radar.evidence/v1')
        if args.output:
            _write(Path(args.output), result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if not 0 <= args.max_queries <= 24 or not 0 <= args.max_feeds <= 20:
        raise ValueError('Use 0-24 search queries and 0-20 publisher feeds per scan')
    rows, health = [], []
    if not args.offline:
        rows, health, plan = collect(watch, now, max_queries=args.max_queries, max_feeds=args.max_feeds)
    elif not args.evidence:
        raise ValueError('An offline scan requires --evidence; use radar render to reopen a saved report')
    if args.evidence:
        source = Path(args.evidence)
        if source.stat().st_size > 5_000_000:
            raise ValueError('Evidence import exceeds 5 MB')
        incoming = json.loads(source.read_text(encoding='utf-8'))
        if not isinstance(incoming, dict) or incoming.get('schema') != 'loyalty-radar.evidence/v1' or not isinstance(incoming.get('items'), list):
            raise ValueError('Evidence import requires schema loyalty-radar.evidence/v1 and an items array')
        if len(incoming['items']) > 2000:
            raise ValueError('Import at most 2000 evidence records per scan')
        rows.extend(incoming['items'])
        health.append(dict(id='host-evidence-import', kind='host', status='ok', items=len(incoming['items'])))
    state = Path(args.state) if args.state else config_dir() / 'radar.sqlite3'
    report = build_radar(rows, watch, state, now, health=health, plan=plan)
    root = Path(args.output_dir)
    run_dir = root / (now.strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex[:8])
    # Save the portable report before rendering, so a render failure can be retried without collecting again.
    _write(run_dir / 'report.json', report)
    page = render_report(report, run_dir)
    _write(root / 'latest.json', dict(report=str(run_dir / 'report.json'), html=str(page), generated_at=report['generated_at']))
    print(f"{len(report['cards'])} events; {len(report['notifications'])} new local notifications; {len(report['rejected'])} rejected rows")
    print(f'HTML: {page}')
    print(f'JSON: {run_dir / "report.json"}')
    print(f'Changes: {run_dir / "changes.json"}')
    print(f'Atom: {run_dir / "notifications.atom"}')
    return 2 if not any(row['status'] == 'ok' for row in health) else 0


def register(subparsers: Any) -> None:
    radar = subparsers.add_parser('radar', help='Discover and track news, offers and member reports for your interests.')
    commands = radar.add_subparsers(dest='radar_command', required=True)
    for name in ('watch', 'plan', 'scan'):
        parser = commands.add_parser(name)
        parser.add_argument('--interest', action='append', help='Program, hotel group, airline or alliance; repeat as needed.')
        parser.add_argument('--topic', action='append', choices=list(topics()))
        parser.add_argument('--days', type=int, help='Evidence window, 1-90 days; default 14 or the saved watchlist window.')
        parser.add_argument('--watchlist', help='Watchlist JSON path; defaults to the user configuration directory.')
        parser.set_defaults(func=command)
        if name == 'plan':
            parser.add_argument('--output', help='Save the search plan as JSON for host search tools.')
        if name == 'scan':
            parser.add_argument('--output-dir', default=str(output_dir() / 'radar'))
            parser.add_argument('--state', help='Override the durable SQLite event history path.')
            parser.add_argument('--evidence', help='Import dated evidence from the host agent search/read workflow.')
            parser.add_argument('--offline', action='store_true', help='Only ingest supplied evidence; make no network calls.')
            parser.add_argument('--max-queries', type=int, default=24)
            parser.add_argument('--max-feeds', type=int, default=8)
    catalog = commands.add_parser('catalog')
    catalog.set_defaults(func=command)
    render = commands.add_parser('render')
    render.add_argument('--input', required=True)
    render.add_argument('--output-dir')
    render.set_defaults(func=command)
    latest = commands.add_parser('latest')
    latest.add_argument('--output-dir', default=str(output_dir() / 'radar'))
    latest.set_defaults(func=command)
