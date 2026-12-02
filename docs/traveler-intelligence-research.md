# Traveler Intelligence: Community Research and Search Design

Research date: **2026-12-02, Asia/Shanghai**. Scope: public, read-only research for an English-first loyalty intelligence skill. This document proposes product behavior; it does not claim the radar, persistence, or notification capabilities below are already implemented.

## Product Decision

Build an **interest-led discovery and verification tool**, not another general travel-news digest. A traveler follows loyalty programs, hotel groups, airlines, or alliances. The tool searches for relevant events, follows the evidence back to the responsible organization, and produces a small set of dated cards explaining what changed, who might qualify, and what to check next.

Community discussions are useful discovery signals and firsthand user experiences. They are not authoritative program terms or live booking inventory. The product should keep these roles separate. English source material can be clustered and summarized in English without a translation service; translation should remain optional and must not block an otherwise valid English report.

## Method and Limits

- Used the `agent-reach` search route through Exa, supplemented by public web search and page reading. No account login, cookies, private groups, purchasing, or access-control bypass was used. Flyert was excluded.
- Selected ten original discussion pages across two independent platforms: FlyerTalk and Reddit, including `r/awardtravel`, `r/Hilton`, and `r/unitedairlines`. Samples were chosen for concrete traveler decisions and failure modes, favoring 2026 discussions. Some older 2026 examples remain because they illustrate withdrawals and rule changes particularly clearly.
- This is a purposive qualitative sample, **not a representative popularity study**. No vote, reply, view, or market-share ranking is asserted. Search visibility, long threads, and repeated coverage do not establish how many travelers care about a topic. The taxonomy is a product hypothesis informed by the examples below.
- `Index` means public search output exposed the original page's text. `Read` means the web reader also returned its discussion body; that reader may serve a cached representation. Two FlyerTalk direct-read attempts failed; further direct retrieval was stopped. No proxy, alternate host, or printer view was used to get around a denied request. Printer-view links below were returned independently by search.
- Dates below describe visible post dates where available, not crawl times. Relative timestamps and index dates can disagree. Unknown absolute dates stay unknown. Neither an indexed page nor a successful read proves present availability, an active promotion, or reliable unattended ingestion.

## Ten Original Discussion Samples

The observations in this table describe what participants discussed, not independently confirmed offer terms. The final column is a product inference.

| ID | Original discussion | Date evidence and access | Observed question or signal | Product implication |
| --- | --- | --- | --- | --- |
| C1 | FlyerTalk: [Hilton Q4 More Points to Play](https://www.flyertalk.com/forum/hilton-hilton-honors/2223817-2026-q4-promo-more-points-play.html?nojs=1) | Post dated 2026-09-18; Index | Members discuss registration, qualifying properties, and whether consecutive reservations count as separate stays. | A promotion card needs qualification and stay-counting rules, not just the headline bonus. |
| C2 | Reddit `r/Hilton`: [Any new points offers lately?](https://www.reddit.com/r/Hilton/comments/1wgaqcy/any_new_points_offers_lately/) | Index dated 2026-09-14; Read | Users share official offer links but report different eligibility results. | Preserve `targeted` and `eligibility_unknown`; another person's enrollment is not proof of the reader's eligibility. |
| C3 | Reddit `r/awardtravel`: [Transfer to Flying Blue or Virgin Atlantic?](https://www.reddit.com/r/awardtravel/comments/1y0axjc/transfer_to_flying_blue_or_virgin_atlantic/) | Index dated 2026-11-19; Read shows a relative timestamp, so absolute date not reconfirmed | A traveler compares transfer bonuses against home airport, intended travel, fees, and available redemptions. | Link a transfer opportunity to the user's route and receiving program, not simply the largest percentage. |
| C4 | FlyerTalk: [ANA award availability, page 28](https://www.flyertalk.com/forum/all-nippon-airways-ana-mileage-club/2055053-ana-award-availability-28-printerfriendly.html?pp=40) | Posts dated 2026-10-20; Index | Members report apparently available seats changing to waitlist later in the booking flow. | Distinguish a search-result sighting, waitlist, and completed booking; never describe a forum sighting as guaranteed inventory. |
| C5 | FlyerTalk: [Withdrawn Turkish Airlines Vancouver-Sarajevo premium fare](https://www.flyertalk.com/forum/mileage-run-discussion/2215690-prem-fare-gone-tk-j-yvr-sjj-430-one-way-9-printerfriendly.html) | Posts dated 2026-04-03; Index | Participants report cancellation messages after an unusually low fare; the thread title marks the fare gone. | Withdrawal evidence must update an existing card and suppress fresh deal alerts, even if travel dates are still in the future. |
| C6 | Reddit `r/unitedairlines`: [When did matched status take effect?](https://www.reddit.com/r/unitedairlines/comments/1y33c1r/people_who_status_matched_when_did_your_status/) | Recent relative timestamps; absolute post date not established; Read | A user distinguishes match approval, an activating flight, and actual account status; a reply links United's terms. | Track activation requirements separately from application approval and final status validity. Do not turn a personal backend problem into a systemwide outage claim. |
| C7 | FlyerTalk: [Aeroplan reward-chart changes effective June 2026](https://www.flyertalk.com/forum/air-canada-aeroplan/2216968-changes-aeroplan-flight-rewards-chart-effective-june-1st-2026-a-2.html?styleid=22) | Posts dated 2026-06-02 and 2026-06-03; Index | Members discuss partner inventory differences around a chart update. | Separate a confirmed pricing-policy change from uncertain explanations of inventory behavior. |
| C8 | FlyerTalk: [Flying Blue reward-ticket lounge and refund changes](https://www.flyertalk.com/forum/air-france-klm-other-partners-flying-blue/2222468-changes-fb-reward-tickets-cheapest-options-lose-lounge-access-refund-rights-9.html?styleid=24) | Posts dated 2026-08-30 and 2026-08-31; Index | Discussion combines ticket benefits, quoted award prices, and reports of phantom availability. | Keep cabin, fare family, lounge entitlement, and refundability separate; a low award price does not establish the benefits included. |
| C9 | FlyerTalk: [United delayed or cancelled international flights, 2026](https://www.flyertalk.com/forum/united-airlines-mileageplus/2210272-consolidated-delayed-cancelled-international-flights-2026-a-6-printerfriendly.html?pp=40) | A visible post dated 2026-05-19; Index | Travelers discuss disrupted international journeys and onward travel. | Match disruption alerts to actual routes and dates, then check carrier notices; broad complaints should not trigger every subscriber. |
| C10 | FlyerTalk: [Southwest schedule-extension discussion, page 96](https://www.flyertalk.com/forum/southwest-airlines-rapid-rewards/527240-official-schedule-extension-prediction-thread-96.html?styleid=24) | Posts dated 2026-07-16; Index | Members discuss schedule releases and newly appearing routes. | Discover route and booking-window changes, while distinguishing predictions from an airline announcement or a loaded schedule. |

These examples support investigating eligibility, bookability, timing, withdrawals, and changed rules. They do not establish a statistically ordered list of the community's most popular topics. BoardingArea/InsideFlyer articles can be additional discovery leads, but syndicated articles or repeated quotations must not count as independent community confirmation.

## Actionable Topic Taxonomy

Proposed stable topic IDs follow. Assign one primary topic plus optional secondary topics. Keep event status and evidence quality in separate fields. A deal being withdrawn is a state change, not a new topic. Normalization should use the event's facts rather than a keyword alone.

| Topic ID | Include and exclude | Minimum useful card details | Primary verification target |
| --- | --- | --- | --- |
| `promo` | Hotel earning promotions, fare sales, points-purchase bonuses, and registration offers. Exclude timeless affiliate roundups with no new offer. | Program, offer type, market, targeted/public, registration and booking deadlines, travel/stay window, eligible rate/property rules, cap and total cost where relevant. | Program offer page, registration terms, participating-property list, and the official purchase flow linked by the program. C1-C2 motivate eligibility handling; points purchases are a proposed adjacent subtype, not a separately validated sample. |
| `transfer_bonus` | Bank-to-program or program-to-program incentives and changed transfer ratios. Distinguish base ratio from temporary bonus. | Sender and recipient IDs, market, base ratio, bonus, cap, minimum, deadline/timezone, posting conditions, and eligibility uncertainty. | Sender's offer terms plus recipient rules; an account-only offer remains unverified for the reader. C3. |
| `award_space` | Reported seat or standard-room availability, release patterns, and booking failures. Exclude cash inventory presented as award inventory. | Booking program, operating airline/property, route, travel dates, cabin/room, seats/rooms reported, points plus cash/currency, observation time, waitlist/phantom caveat. | The exact program's booking path for the same itinerary and passenger count, not another program's calendar. C4 and C7-C8. |
| `mistake_fare` | Suspected unusually low cash or award pricing and subsequent honor/cancellation reports. Do not classify every discount as an error. | Seller, route/property, cabin/room, dates, total price, currency, point of sale, first/last sighting, suspected vs acknowledged error, ticketing and withdrawal evidence. | Seller's actual quote and fare conditions; carrier statement where available. A quote does not guarantee ticketing or honoring. C5. |
| `status_match` | Matches, challenges, fast tracks, extensions, and changed qualification requirements. Separate an offer from an individual account issue. | Existing and target tier, residence, earned/matched-status restrictions, fee, application deadline, activating flight/stay, qualifying activity, challenge window, final validity. | Program's match terms and an authorized application page linked by the program. C6. |
| `program_change` | Earning/redemption rates, surcharges, expiration, partner eligibility, elite benefits, and refund rules changing. Exclude generic corporate news without member impact. | Old/new rule when supported, affected program and market, announcement date, effective date, booked/reissued/traveled applicability, grandfathering and unknowns. | Dated program notice, current terms, reward chart, and partner notice when relevant. C7-C8. |
| `lounge` | Opening/closure, hours, guest limits, entry caps, fare-family or status eligibility changes. Exclude reviews with no relevant change. | Airport/terminal/lounge, operated/marketed carrier, tier/fare/card requirement, guests, operating hours, effective dates, exclusions. | Lounge operator, airline/alliance access policy, airport notice, and card issuer terms where applicable. C8. |
| `disruption` | Strikes, operational cancellations, closures, travel waivers, and relevant rebooking notices. Exclude isolated complaints unless the user is tracking that journey. | Affected airports/carriers/flights, ticket-issue cutoff, travel and rebooking windows, waiver scope, last checked time, uncertain coverage. | Carrier travel advisory, airport operations notice, and the applicable waiver. C9. |
| `route_partner` | New/suspended routes, schedule openings, alliance/member/partner changes, and bookable hotel-program additions. Exclude unrelated aircraft orders or earnings reports. | Operating vs marketing carrier, airports/property, launch/end dates, seasonal days, announced vs loaded schedule, relevant loyalty earning/redemption implications. | Airline/airport newsroom, published timetable, alliance membership directory, and program partner page. C10; alliance expansion is a proposed adjacent use case. |

## Search Playbook

### Start From Interests, Not a Universal News Query

Ask for or reuse the user's followed entities and topic preferences. Geography, home airports, travel windows, cabin, held status, and transferable currencies improve matching but should be optional unless a decision depends on them. Do not request credentials or infer account eligibility.

Resolve a user term to a stable entity ID and an explicit type: program, airline, hotel group, property, or alliance. Preserve aliases and effective-dated relationships. A followed alliance can expand discovery to its verified members; it does not imply that every member's promotion, award inventory, or benefit is shared. A named hotel group is not one uniform eligibility rule across brands and properties.

Avoid ambiguous standalone tokens such as `ALL`, `AA`, `BA`, or `ANA`. Prefer a full program or carrier name with context, then add codes only when combined with airports or other disambiguators. Record the user's match reason on each card, for example `followed_program`, `followed_airline`, `alliance_member`, or `route_match`.

### Query Templates

These are ordinary search-query strings, not shell commands. Substitute `{entity}` with a quoted, resolved name, `{from}`/`{to}` with user-relevant airports, and `{official_domain}` with a verified owner domain. Use the search provider's recency filter where available. `after:YYYY-MM-DD` is an optional provider-specific fallback, not proof of the result's publication date. Run individual variants if a provider does not support `OR` or parentheses.

| Topic | Discovery pattern | Official follow-up pattern |
| --- | --- | --- |
| `promo` | `"{entity}" (promotion OR "bonus points" OR "buy points" OR sale) registration` | `site:{official_domain} "{offer_name}" (terms OR eligibility OR register)` |
| `transfer_bonus` | `"{sender}" "{recipient}" ("transfer bonus" OR "transfer ratio")` | `site:{sender_domain} "{recipient}" (bonus OR transfer) terms` |
| `award_space` | `"{entity}" "{from}" "{to}" ("award availability" OR "award space" OR phantom)` | `site:{official_domain} ("flight awards" OR "reward nights") (availability OR rules)`; use the official booking link for the exact search, not the indexed result as inventory |
| `mistake_fare` | `"{airline}" "{from}" ("mistake fare" OR "error fare" OR "fare gone" OR "ticket cancelled")` | `site:{official_domain} ("pricing error" OR "fare conditions" OR "conditions of carriage")`; also inspect the cited seller's exact quote if publicly accessible |
| `status_match` | `"{entity}" ("status match" OR "status challenge" OR "fast track")` | `site:{official_domain} "status match" (terms OR eligibility OR activation)` |
| `program_change` | `"{entity}" ("award chart" OR devaluation OR surcharge OR expiration OR "benefit change")` | `site:{official_domain} "{program}" (changes OR update OR effective)` |
| `lounge` | `"{airport}" "{airline_or_alliance}" lounge (access OR closure OR guests OR opening)` | `site:{operator_or_alliance_domain} "{airport}" lounge (access OR hours OR policy)` |
| `disruption` | `"{airline}" "{airport_or_route}" (strike OR disruption OR waiver OR cancellation)` | `site:{official_domain} ("travel alert" OR "travel waiver" OR "important notice") "{airport_or_event}"` |
| `route_partner` | `"{airline_or_program}" ("new route" OR "schedule extension" OR "new partner" OR "joins alliance")` | `site:{official_domain} "{entity}" (launch OR schedule OR partner OR joins)` |

For each selected topic, use three bounded lanes:

1. **Official discovery:** the owner's domain plus the topic, not only a follow-up after a blog happens to mention it.
2. **Community discovery:** prepend `site:flyertalk.com/forum/` or `site:reddit.com/r/awardtravel/comments/`; use a relevant program subreddit for hotel/status topics. Leave inaccessible pages as indexed leads, not fetch successes.
3. **Broader discovery:** the entity/topic pattern without a site restriction. Follow editorial reports to their cited original announcements and do not treat a search engine's top position as authority.

Executable examples, with the date window supplied separately by the caller:

```text
site:flyertalk.com/forum/ "Hilton Honors" (promotion OR "bonus points")
site:reddit.com/r/awardtravel/comments/ "Flying Blue" "transfer bonus"
site:capitalone.com "Flying Blue" transfer bonus terms
site:flyertalk.com/forum/ "ANA" "SEA" ("award availability" OR waitlist)
"Turkish Airlines" "YVR" ("mistake fare" OR "fare gone")
site:united.com "status match" (activation OR requirements)
site:aircanada.com Aeroplan "reward chart" changes
site:oneworld.com lounge access exceptions
site:united.com "travel waiver" "LAX"
"Southwest Airlines" "schedule extension"
```

A practical initial budget is two interests, three selected topics, and three lanes: up to 18 discovery queries, then a small number of official evidence checks. This is a proposed cost control, not a coverage guarantee. Deduplicate identical queries; expand only when a relevant unresolved event warrants it. Prefer a rolling seven-day discovery window and a shorter window for urgent opted-in alerts. Refresh an existing card's official evidence even when the original announcement falls outside that window.

Retain permitted feed/search discoveries incrementally rather than assuming a weekly read of a short RSS feed covers the whole week. Show which sources and query lanes ran, failed, or were not attempted. An empty result means no matching evidence was found in that run, not that no offers exist anywhere online.

## Official Verification Entry Points

These owner-controlled pages were found in public search during this research. They are verification targets, not promises that the named examples remain open or that an authenticated booking was tested. Follow the specific offer's current terms before issuing a confirmed card.

| Target | What it can establish | What it cannot establish by itself |
| --- | --- | --- |
| [Hilton sale and promotion terms](https://www.hilton.com/en/p/hilton-sale/) | Offer conditions, regional terms, and links to registration. | That a particular member is targeted or a particular reservation qualifies. |
| [Capital One transfer-partner guide](https://www.capitalone.com/learn-grow/money-management/venture-miles-transfer-partnerships/) | Transfer partners and general transfer conditions; the guide states transferred miles cannot be sent back to the Capital One account. | A current account-specific bonus or available award seats. |
| [ANA flight awards](https://www.ana.co.jp/en/jp/guide/amc/award/) | Official award rules and booking entry points. The page explicitly says availability searches lead to login. | Live inventory in this no-login workflow. Label a card as requiring a user check rather than claiming bookability. |
| [United 2026 status-match campaign](https://promo.united.com/statusmatch/?env=prd&pid=SM2026) | Campaign-specific qualification and challenge terms. | Approval or activation in an individual account; a different campaign may have different rules. |
| [Aeroplan reward-chart change notice](https://www.aircanada.com/ca/en/aco/home/aeroplan/news/2026-an-update-on-the-aeroplan-flight-reward-chart.html) | An official change and its booked/reissued applicability. | A community explanation for disappearing partner inventory or the current price of a particular itinerary. |
| [oneworld lounge policy](https://www.oneworld.com/airport-lounges) | Alliance policy, qualifying conditions, and exceptions. | Admission regardless of fare, operating carrier, local lounge rules, or capacity. |
| [United Jetstream public operational notices](https://jetstream.united.com/Sip_PublicLandingTemplate) | Public advisory and waiver discovery, followed by the actual notice. | That every affected traveler has identical rebooking rights; some trade details may require access unavailable here. |

For new routes and alliances, search the specific airline/airport newsroom and alliance directory, then record the dated announcement and actual effective date. Do not freeze today's alliance membership into a permanent inferred relationship. For suspected mistake fares, the absence of an airline acknowledgment must remain visible; community agreement does not turn a suspicion into an officially confirmed error.

## From Search Results to Cards and Notifications

### Evidence and Event Identity

Use the sequence **discover -> resolve entities -> cluster event -> verify claims -> match user -> render card -> detect material change**. This is the useful product analogue of a research workflow: followed interests produce an evidence-backed shortlist, not an unstructured news dump.

Each card should carry:

- A persistent event ID, primary topic, relevant entity IDs, and the user's match reason.
- A concise claim and practical consequence, with country/market and eligibility left unknown when not supported.
- Separate registration, booking, travel/stay, and policy-effective dates, with timezone and source where available.
- Original community/editorial links plus a direct official evidence link when found; retain provenance, publication time, retrieval time, and the last time each important claim was checked.
- Evidence state such as `community_reported`, `official_terms_found`, `conflicting`, or `unverified`; finding terms verifies only the claims those terms support, not inventory or personal eligibility.
- Event state such as `reported`, `active`, `withdrawn`, `expired`, or `unknown`, separate from notification labels such as `new` and `changed`. Define `active` narrowly as an evidenced, currently in-window offer, never guaranteed bookability.
- Missing information and the next reversible step: inspect terms, check exact inventory, verify eligibility, or watch for an update. No automatic purchase, transfer, registration, or booking.

Cluster by the underlying event, not by URL or similar headlines alone. Prefer an official campaign identifier; otherwise use stable entities and material dimensions such as market, offer type, route, dates, and cabin. Persist identity when a deadline is extended or an offer is withdrawn. A UK campaign and a US campaign, a transfer bonus and a base-ratio change, or two different cabin/date offers must not be merged just because they mention the same brand.

Preserve independent claims and disagreements inside a cluster. Multiple blogs copying one announcement count as one evidence origin. A community poster can supply firsthand experience, but it remains scoped to that poster's account, itinerary, and observation time.

### Notification Rules

- Default to an English digest with `Relevant changes`, `Time-sensitive leads`, and `Watchlist / needs verification`. Separate broad industry news from traveler actions. No relevant new findings is a valid result.
- Send a repeat notification only for a material delta: eligibility, price, relevant dates, availability evidence, official confirmation, withdrawal, or changed rules. A new repost of the same event is not a new alert.
- Make high-frequency award-space and suspected-error-fare alerts explicitly opt-in. A fast alert can be a clearly marked unverified lead; speed must not silently upgrade confidence. Include observation time and recheck path.
- Prioritize a confirmed disruption on a user's upcoming journey over an unrelated large bonus. Rank on interest match, route/date fit, evidence, and verified action deadline. Unknown deadlines do not create urgency; future travel dates are not booking deadlines.
- Keep in-skill cards distinct from delivery. An email/webhook is sent only through an explicitly configured, authorized destination. Report `not configured`, `queued`, `sent`, or `failed` truthfully; rendering a card is not sending a notification.

## Quality Rules and Acceptance Examples

| Rule | Concrete acceptance example |
| --- | --- |
| Separate post date, observation time, and effective date. | A recently bumped thread about a spring fare does not become a new December deal. Unknown absolute dates remain unknown, even when a search result says "recent." |
| Withdrawal overrides a future travel window. | The C5 card remains withdrawn; it is not promoted because a trip date is still in the future. Keep the cancellation evidence attached. |
| Eligibility is not inferred from brand interest. | A Hilton follower sees a targeted offer as `check eligibility`, not `you qualify`. A market-specific offer is not silently generalized to all English-speaking users. |
| Cached calendars and forum reports are not inventory guarantees. | C4 becomes a reported availability issue or a check-required lead, not a "book now" guarantee. A transfer-bonus card never assumes the required award can be booked. |
| Suspected errors remain suspected. | A low quoted fare alone cannot establish an airline mistake; ticket issuance does not establish that it will be honored. Do not encourage nonrefundable follow-on commitments on that assumption. |
| Conditions attach to their exact scope. | Distinguish a challenge's activation deadline from the resulting status expiry; separate operating airline, marketing airline, booking program, and alliance. |
| Public evidence cannot answer private-account questions. | ANA login-gated inventory and targeted offers produce a user-check link and an uncertainty label; no credentials are requested by the research workflow. |
| Search hits are leads, not a trust boundary. | Reject off-topic results and verify the final hostname/path before calling it official. Do not copy telephone numbers or support instructions from unrelated PDFs or search snippets. |
| Access failures are visible and respected. | A 403, CAPTCHA, login wall, or missing page becomes an explicit coverage gap. Do not label indexed text as a successful direct fetch or try to bypass the restriction. |
| Recurring alerts retain identity. | An extension updates the existing event; a withdrawal produces one change notice. Sorting, language, or a new article URL does not create a new event. |
| Uncertainty is not hidden by aggregation. | A failed source/query run is not reported as "nothing changed." Conflicting evidence stays visible, and copied reports do not increase independent-confirmation counts. |

## Recommended Implementation Order

1. **Useful first run:** explicit interests, the nine topics above, bounded multi-lane queries, entity matching, original links, official evidence checks, English cards, and honest coverage/unknown states.
2. **Useful return visit:** persistent event identity, incremental collection, material-change comparison, dismissal/watch preferences, and withdrawal handling. This makes the tool more valuable than another feed reader.
3. **Useful notification:** only after persistence exists, add opted-in urgency and an authorized delivery channel with duplicate suppression and delivery status. Avoid advertising real-time or whole-web coverage without corresponding monitoring evidence.

Evaluate with small, auditable journeys: a Hilton follower finds a promotion but is not assumed eligible; an ANA traveler sees an award lead with a booking check; an Aeroplan follower sees a verified rule change; a withdrawn fare is updated rather than re-alerted; and an identical second run emits no duplicate event. Measure relevance feedback, time to reach primary evidence, duplicate-alert rate, and successful correction of stale cards. Source count, article count, and GitHub stars alone do not establish traveler value.

## Handoff Boundary

This research changes only this document. It adds no source configuration, runtime dependency, network crawler, generated report, or notification destination, and performs no commit or push. The query patterns and taxonomy are ready for implementation review, but source longevity, comprehensive recall, live inventory, and account-specific eligibility were not established by this research.
