# Privacy and Data Handling

Loyalty Radar is a local-first open-source Skill and command-line tool. It has no hosted account system, product telemetry, advertising identifier, or bundled background scheduler in the `v0.2.x` public beta.

This document describes the project's intended data flows. It does not govern third-party websites, translation services, agent hosts, or tools used to install the project.

## Data Loyalty Radar may process

### User configuration

The optional profile can include:

- preferred locale and region;
- airline, hotel, and rental-car memberships;
- travel-card families and transferable-points programs;
- topics, programs, and source packs to prioritize;
- translation-provider settings.

The repository contains only blank configuration templates. `loyalty-radar init` stores real configuration in the platform-standard user configuration directory provided by `platformdirs`, outside the repository.

### Public source data

Collectors may process public article or post titles, summaries, timestamps, URLs, source names, and public author or account handles when available. The common audit JSON may retain original text and the evidence needed to explain an event.

Public availability does not make content free of privacy or copyright concerns. Do not publish real report JSON, bulk source text, or user handles without reviewing the source's terms and the rights of the people involved.

### Generated data

Loyalty Radar may create:

- localized HTML, PNG, and Markdown reports;
- schema-versioned JSON audit data;
- source-health and translation-health records;
- translation caches;
- diagnostic logs that exclude secrets and article bodies by default.

Users choose the output directory and control retention.

The interest radar also saves watchlists, SQLite event history, and local notification files. Online discovery sends the selected interest names and topic queries to Google News and requests configured publisher feeds. Host-assisted research uses the host's search and reading services. Offline evidence import and saved-report rendering make no collection requests. Notification files are local outputs, not delivery to a hosted feed, email, or push service.

### Shareable diagnostics

`loyalty-radar doctor --share` is an explicit, opt-in installation receipt. It reports only the Loyalty Radar version, Python major/minor version, operating-system family, and boolean or enumerated capability checks for the Skill, source catalog, and renderer. It must not include usernames, hostnames, absolute paths, membership/card configuration, cookies, IP addresses, report content, or a generated tracking identifier.

Users may paste this output into the repository's installation-confirmation Discussion. The GitHub account and comment are then public under GitHub's policies. Maintainer automation counts unique external accounts, excluding the repository owner, bots, and duplicate confirmations; Loyalty Radar itself sends no installation receipt.

## Network destinations

### Configured sources

Running collection sends normal HTTP requests to the public URLs enabled in the selected Source Packs. A request may expose ordinary network metadata such as IP address, User-Agent, request time, and requested path to the source and its infrastructure providers.

Collectors must not send account cookies, login credentials, private profile data, or authorization headers to content sources.

When an RSS source explicitly declares `fallback_provider: feedly-public`, a failed direct request may be retried through Feedly's public stream endpoint. This sends the public RSS URL, request metadata, and no personal profile, report text, cookie, or credential to Feedly. The resulting items retain their original source links, and source health records the fallback separately. Removing the declaration disables this behavior.

### Translation providers

Translation runs only after ranking and should send only the selected title and summary text needed for a target locale.

| Provider | Data destination | Key point |
| --- | --- | --- |
| `google-public` | An unofficial third-party public translation endpoint | No key required; availability and privacy terms are not controlled by this project |
| `openai-compatible` | The endpoint configured by the user | May be a hosted provider or a compatible local service such as Ollama |
| `none` | No translation network request | Reports use already localized content or a target-language missing-translation placeholder |

Provider, model, source locale, target locale, and a hash of the original text form part of the translation-cache key. Translation failures must not expose the original in a visible target-language report.

Do not place API keys directly in repository configuration or command history. Follow the selected provider's credential guidance.

### Agent hosts and installers

Codex, another Agent host, Git, uv, package indexes, GitHub, and browser-rendering dependencies may process data under their own terms. Loyalty Radar does not control those tools.

## Local storage and retention

Real configuration, caches, and reports stay on the user's machine unless the user explicitly uploads, shares, or places them in a synchronized directory.

Loyalty Radar does not automatically delete reports because audit retention needs vary. Users can remove configuration, output directories, and translation caches with normal filesystem tools. Uninstalling the CLI or Skill may not remove those user-created files.

The project does not intentionally collect in-product usage metrics. Maintainer workflows may read public GitHub stars, releases, issues, discussions, pull requests, contributors, and repository traffic available to the owner. They also count opt-in installation confirmations from the public Discussion. These repository-level metrics are stored as GitHub Actions artifacts and are not embedded product telemetry.

## Public website and visuals

The public website contains the committed source catalog and, after maintainer review, a sanitized weekly report generated from real public-source scans. The public report may contain source-linked titles, URLs, publication and generation times, metrics, classifications, conservative rule-generated summaries, source-health aggregates, and localized text.

The public report format must not contain the private `original` payload, fetched article or forum bodies, public author handles, comments, evidence summaries, absolute paths, personal membership/card configuration, cookies, IP addresses, or translation caches. The weekly workflow uploads only sanitized artifacts in public repositories. In a private repository, full audit JSON may be retained for 14 days and is accessible to repository readers, not only maintainers. See [GitHub artifact access](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts). Full collection JSON is not committed or deployed to Pages.

Public report pull requests require automated policy validation and a human Top 10 review before merge. A week with insufficient high-confidence events may publish an explicit empty state; the project must not add invented or low-quality events to fill the layout. Test fixtures may use synthetic content only inside the excluded test tree, and release/Public Pages validation rejects mock markers in distributed or deployed files.

## Collection boundaries

Loyalty Radar is designed for publicly accessible material only. It must not:

- authenticate to content sources;
- reuse user cookies or browser profiles;
- bypass CAPTCHAs, paywalls, access controls, or anti-bot systems;
- collect private messages or private account pages;
- silently continue when a source denies access.

Unavailable sources are recorded as failed, skipped, disabled, or browser-assisted in source health.

## User responsibilities

Before enabling, sharing, or contributing a source, review applicable laws, source terms, robots guidance, and content licenses. Before sharing a report, inspect its JSON and visible artifacts for public handles, quoted text, personal configuration, and sensitive business or travel information.

To report a privacy or security issue, follow [SECURITY.md](SECURITY.md).
