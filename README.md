# Loyalty Radar

[简体中文](README.zh-CN.md) | English

> Find the points, miles, hotel offers, and program changes worth your attention. Get a Chinese or English report with sources, dates, and risk labels.

**Public beta:** `v0.1.3`. Run it as an Agent Skill or Python CLI; no hosted account is required.

[Read a report](https://lonelydoctor.github.io/loyalty-radar/en/) · [Install](#30-second-quick-start) · [Report a problem](https://github.com/lonelydoctor/loyalty-radar/issues/new/choose) · [Latest release](https://github.com/lonelydoctor/loyalty-radar/releases/latest)

![Loyalty Radar public source catalog](docs/assets/overview-en.png)

The image is a v0.1.2 archive screenshot. Use the [current source catalog](https://lonelydoctor.github.io/loyalty-radar/en/sources/) for the published configuration.

Loyalty Radar scans public forums, RSS feeds, editorial sources, news indexes, and public datapoints. It groups repeated coverage into one event, ranks the events against a user-controlled profile, and produces a bilingual report with source and collection-health evidence.

It has two reporting lanes:

- **Member radar:** promotions, transfer bonuses, statement credits, status matches, award availability, lounges, bugs, clawbacks, and risk datapoints.
- **Ecosystem radar:** devaluations, partner-contract changes, reimbursement conflicts, benefit-capacity pressure, regulation, loyalty economics, and consumer backlash across the global loyalty industry.

Loyalty Radar does not verify every item against an official program page. It reports what public sources say, labels the evidence quality, and preserves links for review. The [public archive](https://lonelydoctor.github.io/loyalty-radar/en/) contains reviewed snapshots, not a live offer inventory. Check the report date; run a new report for current research.

## Start with your decision

- **Before a trip:** tell the agent your destination, dates, programs, and benefits you actually hold. Ask for relevant hotel and lounge changes, with eligibility still to check.
- **Before transferring points:** ask for transfer bonuses and risks for your programs. Confirm award availability before making an irreversible transfer.
- **Weekly review:** ask for three relevant actions, the evidence behind each, and items to watch. Dates mentioned by a source are not automatically offer deadlines.

The agent uses your stated profile to rank results. English-source reporting can be delivered entirely in Simplified Chinese, or as separate Chinese and English files.

## 30-second quick start

Choose one installation form. Every option uses the same Skill and Python implementation.

### Agent Skills — one command

The shortest tested installation path for compatible agents is:

```bash
npx skills add lonelydoctor/loyalty-radar -g
```

After installation, ask the agent to run a two-week loyalty intelligence report.

### Codex Skill-only Plugin

Install the tagged public Marketplace:

```bash
codex plugin marketplace add lonelydoctor/loyalty-radar --ref v0.1.3
codex plugin add loyalty-radar@loyalty-radar
```

Then ask Codex:

```text
Run my two-week loyalty intelligence report in English.
```

For local development, run `codex plugin marketplace add "$PWD"` from this checkout before the same `codex plugin add` command.

### Agent Skills / Claude-compatible Skill — manual installation

The portable Skill lives at:

```text
plugins/loyalty-radar/skills/loyalty-radar
```

Copy that directory into the skills directory used by your agent. Common examples:

```bash
mkdir -p ~/.agents/skills
cp -R plugins/loyalty-radar/skills/loyalty-radar ~/.agents/skills/loyalty-radar
```

```bash
mkdir -p ~/.claude/skills
cp -R plugins/loyalty-radar/skills/loyalty-radar ~/.claude/skills/loyalty-radar
```

After publication, agents and installers that accept a direct Skill URL can use:

```text
https://github.com/lonelydoctor/loyalty-radar/tree/main/plugins/loyalty-radar/skills/loyalty-radar
```

### Python CLI

Install from a checkout with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/lonelydoctor/loyalty-radar.git
cd loyalty-radar
uv tool install .
loyalty-radar init
loyalty-radar run --mode daily --locale en
```

The package requires Python 3.11 or newer. A published tag can later be installed directly from Git:

```bash
uv tool install "git+https://github.com/lonelydoctor/loyalty-radar.git@v0.1.3"
```

## Common commands

```bash
# One collection pass, two localized report sets
loyalty-radar run --mode daily --locale zh-CN --locale en

# Weekly presentation over the same default 14-day evidence window
loyalty-radar run --mode weekly --locale en

# Narrow the member-level radar
loyalty-radar run --focus credit-card --locale en
loyalty-radar run --focus hotel --locale zh-CN
loyalty-radar run --focus bug --locale en

# Inspect and validate source packs
loyalty-radar sources list
loyalty-radar sources check
loyalty-radar sources validate path/to/source-pack.yaml

# Re-render an existing audit JSON without recollecting sources
loyalty-radar render --input-json path/to/report.json --locale en

# Run the neutral bilingual 14-day public editorial preset
loyalty-radar run --preset public-weekly --no-image --output-dir path/to/private-output

# Export the allowlisted public projection and a privacy-safe install receipt
loyalty-radar audit --input-json path/to/private-output/report.json --policy public --output path/to/report-public.json
loyalty-radar doctor --share
```

The default evidence window is the previous 14 days. Explicit future dates mentioned in those items are tracked for the following 60 days.

## Output contract

Each locale receives its own visible artifacts; one shared JSON file keeps the audit trail.

| Artifact | Purpose | Language behavior |
| --- | --- | --- |
| `*.html` | Responsive, filterable full report | Target locale only; includes language links when both locales exist |
| `*.png` | 2400 x 1800 overview infographic | Target locale only |
| `*.md` | Portable text report | Target locale only |
| `*.json` | Structured audit and integration interface | Original text plus `localized[locale]`, source health, and translation health |

Visible reports never silently fall back to the wrong language. Translation failures use a localized placeholder while the original remains available in JSON.

## Feature matrix

| Capability | Public-beta scope |
| --- | --- |
| Evidence collection | Public RSS, HTML forums, blog comments, news-index queries, and explicitly marked browser-assisted sources |
| Event model | Conservative clustering of repeated evidence into one event |
| Prioritization | Profile relevance, urgency, value, risk, evidence confidence, future dates, and ecosystem impact |
| Member radar | Offers, transfer bonuses, credits, status, award space, lounges, bugs, clawbacks, and risk datapoints |
| Ecosystem radar | Hotel, airline, card, and rental-car structural loyalty signals |
| Localization | Simplified Chinese (`zh-CN`) and English (`en`) visible reports |
| Translation providers | `google-public`, `openai-compatible`, and `none` |
| Rendering | HTML, PNG, Markdown, and schema-versioned JSON; Pillow fallback when Playwright is unavailable |
| Personalization | User-owned profile, membership, card, region, topic, and source-pack configuration |
| End-user scheduling and delivery | Not included in v0.1.x; personal reports are started manually by an agent or user |
| Hosted service and telemetry | Not included |

## Source catalog

The [live catalog](https://lonelydoctor.github.io/loyalty-radar/en/sources/) is generated from the shipped Source Packs. Every run records success, failure, skip, browser-assisted status, and row counts. Flyert was removed in v0.1.3 after persistent HTTP 403 failures; there is no claim of Chinese forum coverage through that site. New feeds supplement existing coverage and remain subject to measured source health.

The weekly GitHub health workflow probes a bounded sample rather than scraping the full catalog. Its sample is balanced across script-eligible Source Packs and rotates each ISO week so lower-priority and industry sources are not permanently hidden behind a P0-heavy prefix. It stores metadata only and opens a deduplicated source-health Issue after two observed P0 failures. Endpoint failures remain evidence about availability, not claims that a source published no news.

FlyerTalk feeds are fetched directly first. If a direct request fails and the source declares `fallback_provider: feedly-public`, Loyalty Radar can read Feedly's public cached stream, while preserving the original thread URL and publication time. Reports count these fallback successes separately. The fallback sends only the already-public RSS URL to Feedly; remove the field in a custom Source Pack to disable it.

| Source pack | Default | Typical coverage | Notes |
| --- | --- | --- | --- |
| `core` | Enabled | High-signal loyalty and travel-card RSS sources | Stable starting set for most users |
| `industry` | Enabled | Loyalty economics, regulation, partner contracts, devaluation, and benefit delivery | Includes focused news-index queries |
| `forums-global` | Enabled | Global airline, hotel, card, and points-and-miles communities | Forum availability can vary |
| `forums-cn` | Optional by locale/profile | US Card Forum | Browser-assisted only; Flyert is no longer collected |
| `experimental` | Disabled by default | Noisy, rate-limited, or unstable public sources | Must remain visibly marked in health output |

The catalog aims for broad coverage of major global programs, not every local loyalty program or every item published on the internet. See [Contributing a source](docs/source-contribution.md) to add a regional source without changing the core package.

## Internationalization

All renderer-owned labels, filters, statuses, errors, and image text come from locale catalogs. Source brands, account handles, metrics, and URLs keep their canonical form.

| Locale | CLI value | README | Report path convention |
| --- | --- | --- | --- |
| English | `en` | `README.md` | filename includes `-en` |
| Simplified Chinese | `zh-CN` | `README.zh-CN.md` | filename includes `-zh-CN` |

Translation happens after ranking, with identical text translated once and reused across events and evidence. Cache keys include provider, model, source locale, target locale, and a hash of the original text. Transient failures receive bounded retries; failed placeholders can be retried on a later render and are never stored as valid translations.

The default `google-public` provider is an unofficial, no-key endpoint. Availability is not guaranteed, and selected text is transmitted to a third party. Use `none` to disable remote translation or `openai-compatible` with a provider you control, including a compatible local Ollama endpoint.

## Configuration and personal data

`loyalty-radar init` creates user configuration outside the repository using the platform-standard application configuration directory. Personal memberships, card holdings, translation caches, and real reports must not be committed.

Repository data assets are limited to:

- empty or generic configuration templates;
- source metadata and public URLs;
- visual assets generated from that committed source metadata;
- approved public-report JSON sanitized to `loyalty-radar-public-report/v1`;
- clearly isolated, non-production fixtures under `tests/`, which runtime and public-site code never load.

Private audit JSON, source bodies, personal profiles, card holdings, and translation caches remain local. GitHub Pages can publish only a reviewed public projection containing localized event text, source names, HTTP(S) links, publication times, labels, numeric anchors, and aggregate collection health. The site build rejects `original`, raw-content, private-profile, and full-health fields and never copies its input JSON into `docs/site`.

See [Privacy](PRIVACY.md) for the full data-flow and retention model.

## Responsible collection boundaries

Loyalty Radar collects only publicly accessible material. Its collectors must not:

- sign in to a forum or use a user's cookies;
- solve or bypass CAPTCHAs;
- evade anti-bot controls, access controls, or rate limits;
- collect private messages, account pages, or non-public benefits;
- teach users to evade a bank, program, merchant, or forum's controls.

Collectors use declared methods, source-specific limits, a recognizable User-Agent, and explicit health states. A `403`, Cloudflare challenge, robots restriction, or parser failure is surfaced as a failed, skipped, or browser-assisted source.

You are responsible for reviewing source terms and applicable law in your jurisdiction before enabling a source pack.

## Public Pages and source catalog

The root, [`/en/`](https://lonelydoctor.github.io/loyalty-radar/en/), and [`/zh-CN/`](https://lonelydoctor.github.io/loyalty-radar/zh-CN/) are report-first landing and archive pages. They render only approved files from `public-briefs/<ISO-WEEK>/report.json` whose schema is `loyalty-radar-public-report/v1`; an absent approved report produces an explicit empty state rather than invented news.

The bilingual Source Catalog Explorer lives at `/en/sources/` and `/zh-CN/sources/`, with `/sources/` as a direct English route. It is rebuilt offline from the committed Source Packs and shows source names, URLs, priority, language, region, and collection method. Counts update with the configuration. Catalog membership is not a claim that a source is currently healthy or published news today.

Release assets use stable paths:

- `docs/assets/overview-en.png`
- `docs/assets/overview-zh-CN.png`
- `docs/assets/report-desktop-en.png`
- `docs/assets/report-mobile-en.png`
- `docs/assets/catalog-en.gif`

Regenerate the factual 1280 x 640 social preview and rebuild its Pages copy with:

```bash
uv run --frozen python .github/scripts/build_public_site.py \
  --render-social-preview docs/assets/social-preview.png
```

The preview uses product metadata: the configured source count, 14-day evidence window, member and ecosystem lanes, and Plugin / Agent Skill / Python CLI packaging. It never reads report events.

The [December product review](docs/product-iteration-2026-12.md) records the reliability findings, source choices, and next traveler-focused priorities. Hosted translation configuration is documented in [Growth Operations](docs/growth-operations.md#hosted-translation).

Visible public report pages show only their target locale and never fall back to original-language content. Each published report includes its generation time, exact 14-day evidence window, future-60-day horizon, collection health, member and ecosystem lanes, full event titles, source times and links, and action, risk, and confidence labels. Raw source bodies are never rendered.

## Architecture

The same implementation is packaged once inside the portable Skill and exposed through three entry points: Codex Plugin, Agent Skill, and Python CLI. See [Architecture](docs/architecture.md) for module boundaries, data flow, JSON compatibility, and trust boundaries.

```text
.agents/plugins/marketplace.json
plugins/loyalty-radar/
  .codex-plugin/plugin.json
  skills/loyalty-radar/
    SKILL.md
    agents/openai.yaml
    scripts/loyalty_radar/
    references/
docs/
tests/
pyproject.toml
```

## Contributing

If a report helped you make a travel decision, [star the repository](https://github.com/lonelydoctor/loyalty-radar) or share its dated report link. For useful feedback, include the source URL, what was wrong, and the expected behavior. Suggest regional sources through the source contribution guide; no personal account details are needed.

Issues and pull requests are welcome during the public beta. Start with [CONTRIBUTING.md](CONTRIBUTING.md), especially the fixture-only PR test rule and the [source contribution guide](docs/source-contribution.md).

- Report security issues privately as described in [SECURITY.md](SECURITY.md).
- Follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Review the [migration guide](docs/migration-from-loyalty-intel-digest.md) before moving from the personal predecessor Skill.

## License and affiliation

Code and original documentation are available under the [MIT License](LICENSE).

Loyalty Radar is an independent open-source project. It is not endorsed by or affiliated with any airline, hotel group, bank, card network, rental-car company, forum, publisher, alliance, or loyalty program. Product and company names identify the programs discussed and remain the property of their respective owners. See [TRADEMARKS.md](TRADEMARKS.md).
