# Changelog

All notable changes to Loyalty Radar will be documented in this file.

The project follows [Semantic Versioning](https://semver.org/). The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.2.0] - 2026-12-03

Interest-led, English-first traveler research. The planned 0.1.3 was not published; its unreleased reliability fixes are included here, not recorded as a separate release.

### Added

- Interest watchlists for loyalty programs, hotel groups, airlines, and alliances, with explicit carrier selection rather than automatic alliance-member expansion.
- Three-lane search plans (`official`, `community`, `web`), bounded Google News RSS discovery and English publisher RSS collection, plus dated host-read evidence imports and an offline scan path.
- SQLite-backed event and notification history scoped to a watchlist, with new, updated, withdrawn, and unchanged observations.
- English HTML and Markdown event cards, saved-report reopening, and local `changes.json` and Atom notification files. These files do not send email or push messages and do not provide live inventory.
- Publisher-provided RSS from The MileLion, Frequent Flyer Bonuses, and Live From A Lounge, with original links and publication times retained.
- Bilingual report search and filters for vertical, action, and priority, plus dated snapshot and stale-report warnings.
- Traveler decision guidance for pre-trip checks, transfers, and weekly reviews in the packaged Skill.
- Hosted weekly translation can use a configured HTTPS OpenAI-compatible service through repository variables and an optional Actions secret, without committing credentials.
- Hosted scans now use a disclosed, direct-first Feedly public-cache fallback for FlyerTalk feeds that reject GitHub Actions runners; cached items retain their original thread URLs and publication times.
- Public reports, source catalogs, and health diagnostics now show fallback usage separately from direct source success.
- Weekly report automation now opens a deduplicated blocker Issue with a manual compare link when repository permissions prevent GitHub Actions from creating the review Pull Request.

### Changed

- English is the default weekly publication language and translation is explicitly optional. English collection and audit use the same source-language scope; generated explanations no longer depend on translating Chinese templates.
- Public reports declare their languages and must include English. Audits and outreach check those declared languages, while old bilingual archives remain supported. Missing translations are not invented as pages or drafts.
- Packaged Skill and README workflows start with user interests, host search and original-page reading, actual source dates, local scans, and reopening saved cards.
- Retired the nine persistently blocked Flyert sources from both current packs and the legacy registry. Source catalogs and validation now follow the configured source count.
- Translation deduplicates text, validates complete batches, retries transient failures within bounds, and retries prior failed placeholders instead of caching them as success.
- Repository descriptions and installation paths emphasize concrete traveler outcomes and reviewed, source-linked reports.
- Weekly public briefs and rotating source-health probes run on macOS hosted runners for more representative production connectivity.

### Fixed

- Public repositories upload only sanitized weekly artifacts, not full collection JSON; private-repository artifacts follow repository read permissions.
- English passthrough does not require a writable translation cache; collected evidence is saved before localization or rendering so it can be reopened after a failure.
- English-only public reports can generate outreach drafts without a Chinese translation. Reusing an output directory removes stale generated Chinese drafts while retaining unrelated files.
- Wheel and source packaging includes the radar image and interest/topic YAML catalogs.
- Missing GitHub traffic is no longer reported as zero; repository path views are not presented as GitHub Pages visits, and campaign age is not capped at 30 days.
- Explicitly ended offers, including Gone markers in the latest evidence, are demoted to watch-only even when an advertised end date remains in the future.
- Exhausted HTTP 429 translation retries stop the remaining batches for that localization pass; failed text can be retried on a later render.
- Empty or mismatched public-cache streams are rejected instead of being counted as successful source fetches.

## [0.1.2] - 2026-07-18

Public-report quality and review-first growth automation release.

### Added

- A neutral `public-weekly` preset, deterministic public-report audit policy, and privacy-preserving `doctor --share` installation receipt.
- Weekly real-report PR generation, daily growth metrics, source-health escalation, reviewed announcement drafts, and a public 30-day growth tracker.
- Bilingual Pages report archive and source explorer built only from sanitized, source-linked public report data.

### Changed

- Public scans now expose per-source progress and apply stricter event clustering, source-time, question, and evergreen-content rules.
- Release validation covers the Agent Skill installer, Plugin and Skill archives, clean-room CLI installation, and public-data hygiene.

### Fixed

- Elevated welcome offers are no longer misclassified as policy changes merely because they are ending soon.
- Duplicate Chase-to-IHG transfer bonuses, Marriott award-price reports, and JAL partnership coverage now cluster consistently.
- Blog comments no longer add incidental brands or ecosystem signals to the parent event, and Flyert board dates are retained when present.
- CJK font discovery now includes common macOS, Linux, and Windows families for readable PNG output.

## [0.1.1] - 2026-07-15

Public-beta packaging and source-health hardening release.

### Changed

- Weekly source-health checks now balance their bounded sample across Source Packs and rotate candidates by ISO week instead of repeatedly probing the same P0-heavy prefix.
- Runtime report footers and JSON product metadata now use the installed package version instead of a hardcoded release string.
- README installation examples now target the latest immutable patch tag.

### Fixed

- Source distributions no longer bundle deterministic test fixtures or repository-only CI, Pages, and tooling files.
- CI and release packaging now inspect every wheel, source archive, Plugin ZIP, and Skill ZIP for test paths, mock-report markers, private paths, and common secret formats.
- The first public release is now recorded with its actual publication date.

## [0.1.0] - 2026-07-11

First public-beta release.

### Added

- Public-beta repository packaging for a Codex Skill-only Plugin, portable Agent Skill, and Python CLI.
- Simplified Chinese and English report contracts with locale-specific HTML, PNG, and Markdown output.
- Schema-versioned JSON with original and localized event text, source health, and translation health.
- Five extensible source packs: `core`, `industry`, `forums-global`, `forums-cn`, and `experimental`.
- Translation-provider interface for `google-public`, `openai-compatible`, and `none`.
- Bilingual public Source Catalog Explorer generated only from committed source metadata.
- Open-source governance, privacy, security, source-contribution, architecture, and migration documentation.

### Changed

- Product and Skill identity standardized as **Loyalty Radar** / `loyalty-radar`.
- Personal profile and card holdings moved out of the repository into platform-specific user configuration.
- Visible reports localized from centralized dictionaries instead of renderer-owned hardcoded labels.
- Default evidence window standardized to 14 days with a 60-day future-event watch horizon.

### Compatibility

- `run_digest.py` remains a compatibility entry point for legacy arguments and emits a deprecation notice.
- Legacy report fields such as `title_zh` and `summary_zh` remain readable during the v0.1 series.
- The predecessor `loyalty-intel-digest` Skill remains separate and untouched.
