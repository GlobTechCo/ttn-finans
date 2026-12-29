# TTN publication gate

## Mandatory length and self-review, October 30

- Every newly commissioned article and substantive rewrite must contain at least 700 words in its body paragraphs, regardless of section or news/explainer format. Headlines, decks, subheadings, captions, sources and related reading do not count. This replaces the former 600-word requirement for new news articles. Do not rewrite unrelated historical coverage merely to change its length.
- The editor owns factual, editorial and visual self-review before showing a result or publishing it. Compare proposed covers with the catalog for recurring faces, settings and compositions, not only identical files. A criticism of a repeated person does not prohibit people: retain varied, naturally placed people where the scene calls for them. Never replace a failed image with a superficially altered repetition or an implausibly empty working scene.
- Enforce the paragraph minimum with `scripts/audit_article_lengths.py` and the publication checks. A technical pass does not excuse weak sourcing, filler, repetition or a cover below the editorial-fit threshold.

## Social distribution and standalone decks, agreed October 29

- Write each article deck so it remains understandable alongside the headline when copied into a social post. Include a concrete factual hook or consequence, name the relevant subject where needed, and complement rather than repeat the headline. Avoid vague teasers and unsupported promises.
- Prepare a short Instagram caption for newly commissioned packages alongside the separate portrait artwork specified in the visual policy. Use the headline/deck as appropriate and a neutral navigation line such as "Full story via the link in our bio." The owner keeps a permanent website link in the Instagram profile; do not assume a URL copied into the post caption is clickable.
- Facebook and Threads copy may retain the direct article URL. Keep the platform variants distinguishable for manual posting. Stories for each article are optional, not a required publishing step. A profile-link landing page was discussed as a possible later improvement and has not been commissioned.
- These distribution instructions do not authorize automatic social posting, account changes, UTM changes or adding calls to action to website articles. Preserve the existing website editorial rules.

Apply alongside `.agents/skills/ttn-editorial/SKILL.md`, the project-wide rules. This file owns the detailed commissioning, freshness, approval and date gates. The latest explicit user instruction overrides an older rule only within its scope.

## Standing commissioning instructions, October 19

- Source breadth, reaffirmed October 22: search widely across financial, economic, technology and crypto reporting, including major international publications, specialist outlets and direct primary sources. Any outlet, company, network, tool or plugin named by the owner is an additional lead, never an exhaustive whitelist or a boundary on discovery. Follow the direct-source discovery and candidate-review requirements below. This changes editorial research, not the News Aggregator provider configuration.
- For a three-article package, aim for one relevant current story each in Market Analysis, Tech & AI and Crypto. Investigate all three broadly. Freshness, significance and verification still take precedence over filling a quota; explain any section gap before substituting another topic.
- For Market Analysis and Tech & AI, preserve active TradingView ticker controls below an article when it mentions supported instruments. Build them from reviewed catalog tickers and explicit instrument names in the editorial text; do not confuse a publisher or exchange company with a stock index. Include the chart controller, verify the actual instrument/provider, and check mouse/keyboard activation. The shared refresh and site checks enforce coverage for new and existing articles.
- Keep working notes, prompts and technical logs internal. Do not send the owner MD files or technical-artifact links unless explicitly requested; report completed results and relevant article links concisely.

- A request to find and analyze news topics includes source verification, original article writing, distinct generated covers, relevant internal links, search/social metadata, publication and live verification. Do not require the user to repeat these steps. Audience-interest analysis is an internal selection aid and must not appear as scores or popularity claims in articles.
- Finance remains the core remit: the economy, monetary policy, banking, corporate finance and markets. Include equities, foreign exchange and crypto alongside Tech & AI when significant current events justify coverage. Do not impose a quota for any beat or substitute a stale item to fill a package.
- Publish separately reviewed articles sequentially when practical. Set each initial publication timestamp at its actual release, preserve that instant thereafter and use dateModified for substantive updates. Never manufacture intervals, backdate a story or vary timestamps merely to make simultaneous publication look organic.

Updated following the user's editorial correction on October 17, 2026.

- Inspect Market Analysis, Tech & AI and Crypto, but publish only when a significant, separately verified new event qualifies within the requested hour. A pair is a target, never a quota.
- If neither section has a qualifying event, publish nothing. If one section has no qualifying event, skip that section. Never fill it with a reserve topic, old report, background explainer or speculative corporate claim simply to meet a count.
- Record the earliest verified event/primary release and first reporting time, with timezone. An update, syndication time or later outlet confirmation does not reset an unchanged event's age.
- Review the October 17 withdrawal audit (`editorial-audit-20261017.json`, recoverable from Git history when absent from the working tree) before selecting a potentially repeated or withdrawn topic. Do not republish withdrawn IDs or their old drafts from editorial queue files. A genuinely material subsequent event requires a new review and a distinct article.
- Check the last several articles in the section for company and topic concentration. Separate events about one company do not automatically make a balanced news feed.
- Match the cover directly to the main reported event. Avoid tenuous illustrative connections such as a biological laboratory for a broad GDP scenario. Use verified references for specific products, people and named architecture. Respect `editorial-visual-policy.md`.
- User-requested image corrections must be previewed and specifically approved before any replacement is published. Removal of a weak article is permitted when authorized; it does not authorize an unseen replacement image.
- Keep source facts, assumptions and analysis distinct. A company model is not an independently validated forecast. Lack of access is not evidence of falsity, but insufficient verification is a reason to withhold a new publication.
- Never claim successful publication or withdrawal until the deployed catalog and direct URLs have been checked.

- Preserve published URLs that readers may have shared. A missed hourly freshness gate alone is not grounds to delete an existing accurate article. Correct verified errors at the existing URL; reserve withdrawal for a documented substantive reason. The user explicitly restored the New York Fed survey and Slovakia Tesla articles on October 17; do not remove them again on freshness grounds.

- Public dates and publication times target US readers: use America/New_York (Eastern Time, automatically EST/EDT), a 12-hour clock and the shared editorial-meta.js formatter in cards and article bylines. Scheduling in Kyiv time does not determine the reader-facing timezone. Preserve original timestamp instants and do not invent a time for legacy dates without an explicit timezone. All three sections use the shared TTNArchive.card component and editorial-meta.css for author, date and description styling.

## Reader-focused journalism review, October 22

Use Reuters standards (https://reutersagency.com/about/standards-values/) and AP sourcing principles (https://www.ap.org/about/news-values-and-principles/telling-the-story/) as references for verification, attribution, balance and clear distinctions between fact, allegation and analysis. Follow Google’s people-first guidance and contextual link practices (https://developers.google.com/search/docs/crawling-indexing/links-crawlable): useful original reporting and reader understanding take priority over clickbait, keyword stuffing or a fixed link count. Review the lead, stakes for the reader, specific comparisons, source transparency, informative subheads and story-specific imagery before publication. Distribute useful internal links through the text rather than reserving them for a closing paragraph or Related reading box. Audience growth is an objective, not a promised outcome.

## Additional discovery sources, requested November 4

Include the following owner-requested sources in editorial news discovery when relevant to the section and event. They supplement the existing broad search and primary-source checks:

- The Register: IT, enterprise technology and infrastructure.
- Trending Topics: startups and technology.
- Dealroom: venture-capital data, startup funding and ecosystem analysis.
- ChainCatcher: fintech, blockchain and digital-asset developments.
- Binance News: crypto news leads and exchange announcements.
- KuCoin News: crypto news leads and exchange announcements.
- Longbridge: finance, markets and corporate developments.
- Ground News: aggregated coverage and discovery of original reporting.
- Hacker News: IT and developer-community leads.
- Reddit: developer-community discussions and leads.

Follow aggregator and community links to the original publication, announcement, filing, technical documentation or other relevant primary evidence. Treat posts, comments, trending rankings and exchange-affiliated news as leads or attributed claims; verify material facts independently where appropriate. An exchange's own product announcement is primary evidence for what that exchange announced, not independent confirmation of investment, adoption or performance claims. Preserve original event times and the existing freshness, significance, verification and duplicate-story gates. This addition applies to editorial research only; it does not modify the website's News Aggregator configuration or activate background monitoring.

## Broad discovery and direct primary sources, October 22

- Begin each commissioned search with a broad scan across the requested sections and time window. Compare a varied pool of candidate events before selecting the strongest stories. Do not stop discovery simply because the requested number of publishable topics has been found, and do not use the first three convenient results as the default package.
- Search both major international reporting (for example Bloomberg, Reuters, The Economist and financial/business publications) and specialist/local-market reporting relevant to the event. These examples, including Watcher.Guru, are non-exclusive. A provider list, search tool, plugin or aggregator feed must not define the limits of editorial coverage. Continue discovery through other available search routes and primary sources when one route is incomplete.
- Inspect official sources proactively for news discovery, not only after a media article supplies a topic. Read relevant company newsrooms, investor-relations releases, earnings materials, securities filings, product announcements and public regulatory notices. Apply this to finance, technology and AI as well as crypto; do not concentrate only on companies already covered by TTN.
- For stablecoins, directly check issuer announcements and relevant reserve/attestation, redemption, product and regulatory disclosures. Tether/USDT and Circle/USDC are examples, not the complete universe. Distinguish the issuer, the token, the issuing entity and the jurisdictions or products involved.
- For blockchain ecosystems, directly inspect relevant foundation/developer announcements, technical blogs, upgrade documentation, governance proposals, official code releases and network-status notices. Include Bitcoin, Ethereum, XRP Ledger and Solana when relevant, while actively considering other networks, layer-2 systems, DeFi protocols, exchanges, custody, payments, tokenization and security developments. Do not treat Bitcoin as a company, a foundation as the sole voice of a decentralized network, or Ripple and XRP Ledger as interchangeable sources. Choose primary sources appropriate to the specific claim, including client developers and network governance where relevant.
- Read underlying materials and distinguish proposals, announced schedules, actual activation, measured results, incidents and resolved incidents. Record original publication/event times and timezones; a later syndicated article or edited post does not renew the event's age. Use regulators, court records, filings, independent technical evidence and additional reporting to check important claims. A company's public announcement is an attributed source, not independent confirmation of its commercial or performance claims.
- Keep a concise internal candidate record with event, section, original time, primary source, verification status and selection/rejection reason. Check whether a stronger development was missed, whether the selected stories unnecessarily repeat one company/theme and whether significant primary-source announcements were overlooked. Do not send the owner research logs, prompts or extra files unless requested.
- Apply this process whenever performing editorial research. Do not claim continuous/background monitoring or an active recurring delivery merely because this policy names sources; operational automation must be inspected and verified separately before making such a claim.


### Historical length review, November 4, 2026

The owner explicitly commissioned a review and shortening of the 85 articles published October 29–November 4. Their reviewed paragraph text is recorded in `editorial_length_reviews.py` with a SHA-256 digest, count, date and editorial rationale. These exact versions may be shorter than 700 words where the reporting does not warrant additional length. This is not a general reduction of the publication minimum: any subsequent body edit invalidates that article’s exception and restores the normal gate. Headlines, decks, sources, related links and site furniture do not count toward body length.

## Search titles, timestamps and article charts

Write a complete, unique English seoTitle of 13–51 characters including spaces and punctuation. The site appends ` | TTN Finance` (14 characters). Validate the final 65-character limit before approval and before packaging. Rewrite overlong titles for meaning, keeping attribution and material qualifiers. Never cut a title mid-thought. The visible H1 and social headline are independent.

Use America/New_York with the actual EST or EDT offset for all timed preparation, publication and modification fields. Preserve the instant when converting historical timestamps. Keep a historical calendar date alone if no reliable time exists. Never infer midnight. Use a 12-hour Eastern clock for readers.

Crypto articles have no inline TradingView ticker controls. Keep site-wide market widgets. For Market Analysis and Tech & AI, verify the company, exchange and instrument for each ticker before publishing.
