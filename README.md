# Loyalty Radar

English | [简体中文](README.zh-CN.md)

**Follow your loyalty programs. Find relevant news, offers, and reported pricing errors. See what changed since your last scan.**

`v0.2.0` is an English-first Agent Skill and Python CLI. Choose the programs, hotel groups, airlines, or alliances you care about; get source-linked event cards and a local change history. No translation API or hosted account is needed for the interest radar.

[Quick start](#30-second-quick-start) · [Agent workflow](#use-it-with-an-agent) · [Reviewed weekly archive](https://lonelydoctor.github.io/loyalty-radar/en/) · [Feedback](https://github.com/lonelydoctor/loyalty-radar/issues/new/choose)

![Loyalty Radar](plugins/loyalty-radar/skills/loyalty-radar/scripts/loyalty_radar/radar-icon.png)

## What to follow

| Your question | Topics to watch |
| --- | --- |
| Is there a useful offer for my next stay? | Hotel promotions, points offers, status matches |
| Is there a better way to book my trip? | Award-space reports, transfer bonuses, fare deals |
| Did the program change something important? | Award pricing, qualification, partners, lounge access |
| Is a deal or member report still worth checking? | Suspected mistake fares, outages, refunds, missing points, clawbacks |

Cards keep publication dates, source links, matched interests, a suggested next check, and a `New`, `Updated`, `Withdrawn`, or `Unchanged` state. Repeated scans reuse local SQLite history instead of presenting every article as new. An article disappearing from a feed does **not** mean its offer was withdrawn.

These are observations, not live availability or confirmed eligibility. A reported mistake fare is a lead to investigate, not a promise that a ticket will be issued or honored.

## 30-second quick start

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/). From a checkout of this version:

```bash
git clone https://github.com/lonelydoctor/loyalty-radar.git
cd loyalty-radar
uv tool install .

loyalty-radar radar watch \
  --interest "World of Hyatt" \
  --interest "Flying Blue" \
  --interest "Star Alliance"

loyalty-radar radar scan --output-dir ./output/radar
```

Open the printed **HTML** path. The scan collects a bounded set of Google News RSS results and English publisher RSS feeds, then filters and clusters dated evidence against your interests. It does not automatically read every original page found through search.

Inspect the available names and topics, or narrow your watchlist:

```bash
loyalty-radar radar catalog
loyalty-radar radar watch --interest "Hyatt" \
  --topic promotion --topic status_match --days 14
```

Use 1-8 interests per watchlist and a 1-90-day evidence window. Unrecognized names become custom interests. An alliance interest searches the alliance itself: add individual airlines explicitly for carrier-specific coverage. Membership and benefit eligibility are never inferred from an alliance name.

Keep separate watchlists with `--watchlist ./output/hotels.json` on `watch`, `plan`, and `scan`. Reuse the same watchlist and SQLite state for meaningful comparisons. `--state` overrides the database location; otherwise it lives in the user configuration directory.

## Use it with an agent

Install the portable Skill with a compatible installer:

```bash
npx skills add lonelydoctor/loyalty-radar -g
```

Then ask:

> Follow World of Hyatt and Flying Blue. Search official announcements, traveler communities, and the wider web for promotions, award-space reports, and program changes from the past two weeks. Read the original pages, preserve their real publication dates, and show me what is new or changed.

The packaged [Skill](plugins/loyalty-radar/skills/loyalty-radar/SKILL.md) gives the agent a reproducible workflow:

1. `radar plan` creates `official`, `community`, and `web` query lanes for the watchlist.
2. The host agent uses its available search and reading tools to find and read original publications. The package does not bundle a general web-search API or browser service.
3. The agent imports English evidence under `loyalty-radar.evidence/v1`, with source URLs and genuine publication dates. Search snippets remain discovery leads.
4. `radar scan --offline --evidence ...` produces cards and records changes without network collection. Omit `--offline` to combine the import with the bounded automatic scan.

```bash
loyalty-radar radar plan --output ./output/search-plan.json

# evidence.json must contain dated observations from pages actually read.
loyalty-radar radar scan --offline \
  --evidence ./output/evidence.json --output-dir ./output/radar
```

Known official domains help label evidence, but an `official` label does not mean the package independently verified every condition. Regional restrictions, enrollment, deadlines, live prices, and award inventory still need checking on the original source.

## Reopen and compare

```bash
# Print the paths from the most recent completed scan.
loyalty-radar radar latest --output-dir ./output/radar

# Use the report path printed above; no new collection or translation occurs.
loyalty-radar radar render --input /path/to/saved/report.json

# A later scan with the same watchlist/state compares against saved observations.
loyalty-radar radar scan --output-dir ./output/radar
```

Each scan saves a separate run directory:

| File | Contents |
| --- | --- |
| `index.html` | Offline-readable cards with search, topic, and change filters |
| `report.md` | Portable text cards and source links |
| `report.json` | Saved `loyalty-radar.radar/v1` report, coverage, and rejected-row details |
| `changes.json` | This run's new local notification records |
| `notifications.atom` | Recent local notification history as an Atom file |
| `search-plan.json` | Queries for follow-up research |

`latest.json` in the output root points to the latest completed run. Pure search leads do not generate change notifications. Failed collection requests remain visible, and retained events are labeled as earlier observations rather than fresh confirmations.

**Notifications are a local outbox.** No email, mobile push, hosted feed URL, background scheduler, or booking action is included. A separate integration would be needed to deliver these files elsewhere.

## Coverage and evidence limits

The automatic scan defaults to at most 24 discovery queries and 8 publisher feeds. `--max-queries` and `--max-feeds` control those bounds. Google News is a discovery index, not a complete web search or an official source. The host-assisted workflow can search more broadly, but coverage depends on the host's tools and accessible pages.

Evidence must be relevant, dated, and inside the selected window. Do not substitute the scan time for a missing publication date. A publication date is not an offer deadline; a recent article is not proof that the deal is still available. Source labels distinguish official pages, community reports, publisher reports, and search leads; multiple links do not automatically establish independent confirmation.

The radar supports English evidence and English output. No automatic translation is performed by `radar` commands. It does not connect to loyalty accounts, search live award inventory, buy points, transfer miles, or make reservations.

The broader [source catalog](https://lonelydoctor.github.io/loyalty-radar/en/sources/) also supports the existing weekly reporting workflow. Catalog membership does not guarantee availability. Flyert collection has been removed after persistent HTTP 403 failures. The MileLion, Frequent Flyer Bonuses, and Live From A Lounge supplement the publisher feeds; future availability is measured, not promised.

## Optional weekly briefs and translation

The existing `run`, `render`, and `audit` commands remain available separately from the interest radar. `public-weekly` uses a neutral profile, a 14-day evidence window, English sources, and English output by default:

```bash
loyalty-radar run --preset public-weekly --no-image \
  --output-dir ./output/weekly

# For an explicit bilingual edition, choose a translation provider.
loyalty-radar run --preset public-weekly --locale en --locale zh-CN \
  --translation-provider openai-compatible --no-image \
  --output-dir ./output/weekly-bilingual
```

`none` is the default provider. `openai-compatible` uses `LOYALTY_RADAR_OPENAI_BASE_URL`, `LOYALTY_RADAR_TRANSLATION_MODEL`, and, when needed, `LOYALTY_RADAR_OPENAI_API_KEY`. `google-public` is an explicit alternative using an unofficial endpoint that can rate-limit requests. Translation failures are not successful localized reports.

Weekly reports can include HTML, Markdown, PNG, and private audit JSON. `audit --policy public --input-json /path/to/generated-report.json` creates a separate publication-safe projection; it is **not** an exporter for radar reports. Public audit retains source-health, dates, duplicate, and privacy checks, requires English, and checks additional declared languages. Historical bilingual archives remain readable. Publishing a weekly report still requires human review; local radar files are not automatically uploaded to GitHub Pages.

See [Growth Operations](docs/growth-operations.md#hosted-translation) for optional hosted translation and review-first publication.

## Installation forms

The same implementation ships as a Python package, portable Agent Skill, and Codex Plugin. The portable Skill directory is `plugins/loyalty-radar/skills/loyalty-radar`.

Pin a Git installation or Codex Marketplace installation to `v0.2.0`:

```bash
uv tool install "git+https://github.com/lonelydoctor/loyalty-radar.git@v0.2.0"
codex plugin marketplace add lonelydoctor/loyalty-radar --ref v0.2.0
codex plugin add loyalty-radar@loyalty-radar
```

## Privacy and contribution

Watchlists, evidence imports, SQLite state, reports, and notification history stay on the machine. Keep them outside tracked source files. Online scans send search terms and public-feed requests to the relevant services; the project has no product telemetry. Offline import and reopen require no network. See [Privacy](PRIVACY.md).

Collection uses publicly accessible material only. Do not sign in with account cookies, bypass access controls or rate limits, or treat a blocked source as proof that no news exists.

Useful feedback includes the source URL, the expected interest/topic match, and what was missing, duplicated, or incorrectly marked as changed. Do not attach private account information. See [Contributing](CONTRIBUTING.md), [source contributions](docs/source-contribution.md), and the [research notes](docs/traveler-intelligence-research.md).

If it helps your research, star the repository or share a dated, reviewed report with its source links. Reports should be useful on their own, not require a star or referral to read.

## License

[MIT](LICENSE). Loyalty Radar is independent and is not affiliated with the airlines, hotels, banks, alliances, communities, or publishers it references. See [Trademarks](TRADEMARKS.md) and [Security](SECURITY.md).
