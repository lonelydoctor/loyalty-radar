# Loyalty Radar: December 2026 Product Iteration

## Decision

The next useful step is a trustworthy decision aid, not a larger news feed. A traveler should be able to find relevant changes, understand the conditions, inspect dated evidence, and decide whether to investigate an offer. The product must not present historical reports as live availability or infer eligibility from an attractive headline.

## Observed Problems

- The [December 1 weekly run](https://github.com/lonelydoctor/loyalty-radar/actions/runs/46704733426) collected data but failed its public audit: only 52.4% of P0 sources succeeded against an 80% threshold. All nine Flyert sources returned HTTP 403. The audit correctly stopped publication.
- The public archive's newest approved report was generated on July 17. Successful Pages deployment did not imply current offers. Several later report PRs remained unmerged; automatically merging them would publish stale information and bypass the review contract.
- [Growth tracking](https://github.com/lonelydoctor/loyalty-radar/issues/9) showed no confirmed external adoption at inspection. This is an observed baseline, not proof that nobody visited. Unavailable repository traffic was being confused with zero public-page traffic.

## Source Selection

| Publisher feed | Useful additional coverage | Validation and limits |
| --- | --- | --- |
| [The MileLion](https://milelion.com/feed/) | Singapore, KrisFlyer, regional cards and hotel status | Publisher-declared RSS; HTTP 200; ten dated entries parsed on December 2. Singapore eligibility is not universal. |
| [Frequent Flyer Bonuses](https://blog.frequentflyerbonuses.com/feed) | Hotel promotions, purchase and transfer bonuses | Publisher-declared RSS; HTTP 200; ten dated entries parsed. Registration, country and stay requirements still need verification. |
| [Live From A Lounge](https://livefromalounge.com/feed/) | India and South Asia airline, bank and hotel programs | Publisher-declared RSS; HTTP 200; ten dated entries parsed. General aviation news needs relevance filtering; a Gone offer must not become actionable merely because its advertised end date is in the future. |

These are editorial sources, not airline or bank official terms. They supplement the existing sources; they do not replace Chinese forum datapoints. Successful probes establish current accessibility and parser compatibility, not long-term reliability. Each enters at P1 with per-run health reporting. All nine Flyert sources are removed from built-in collection; no access-control bypass is introduced.

The feeds currently expose only ten entries. A weekly fetch can miss busy-day posts even with a larger local limit. Continuous daily accumulation is a useful future increment, but is not claimed by this release. Publicly cached FlyerTalk responses remain disclosed separately from direct success.

A complete December 2 collection probe succeeded for 45 of 47 script-eligible sources (95.7%), including 11 of 12 P0 sources (91.7%). Fourteen FlyerTalk sources used the disclosed public-cache fallback; two other FlyerTalk feeds failed. All three new publisher feeds succeeded. The local probe used temporary process-local DNS resolution because the machine's configured resolver was unavailable; TLS verification remained enabled. These measurements do not substitute for a hosted-run acceptance test.

The same probe encountered HTTP 429 from the Google public translation endpoint. The bilingual publication audit correctly rejected the untranslated output. A configurable hosted OpenAI-compatible service is supported; no credential is required in code and no rate-limit bypass is attempted. Availability of a translation service remains an operational dependency.

## Implemented Product Changes

- Decision-first Skill behavior: pre-trip checks, transfer decisions, and weekly reviews; reuse provided traveler context, ask only for missing material details, and prefer a short actionable shortlist over a large undifferentiated digest.
- Preserve eligibility uncertainty, country restrictions, source dates and original URLs. Do not infer a card holding, status tier, balance, targeted offer or booking deadline.
- More resilient Chinese and English translation: deduplication, bounded transient retry, complete-response validation and recoverable failures. Original evidence remains in the private audit artifact; only sanitized target-language projections reach public Pages.
- Public report search and combined vertical/action/priority filters, reset and empty states. Content remains readable without JavaScript. Snapshot age is evaluated in the browser, so an old page warns even without another deployment.
- Source counts are generated from configuration rather than hardcoded marketing totals. README links lead directly to reports, installation, feedback and release downloads.
- Growth tracking separates unavailable metrics, repository traffic and unmeasured Pages visits. No tracking pixels or new product telemetry are added.

## Adoption and Measurement

The initial audience is travelers who already hold points or status and want a dated, source-linked weekly review. The first screen and README should make that use clear, while installation examples match released artifacts. A source-linked report is the shareable object; the repository is the installation, contribution and Star destination.

Use confirmed external installations, actionable feedback and accepted source contributions as primary learning signals. Stars are a secondary discovery signal, not evidence that recommendations save money. Do not buy engagement or post automatically to third-party communities. Existing outreach remains a reviewable draft tied to a real approved report.

## Next Product Decisions

1. Retain daily feed entries between weekly reviews to address shallow RSS history; measure missed-window coverage before adding many more sources.
2. Add explicit traveler market and travel-date matching only with a clear profile contract, so Singapore or India card offers do not look universally eligible.
3. Track material changes to the same offer over time, including withdrawal and devaluation, with evidence-backed alerts rather than repeated headlines.
4. Add another output language when its UI dictionary, generated-content checks and translation-quality acceptance can ship together. This release supports Chinese and English, not arbitrary fully localized languages.

Real-time award inventory, automatic transfers or applications, and automatic public-report approval are outside this iteration. Public reports remain human-reviewed snapshots.
