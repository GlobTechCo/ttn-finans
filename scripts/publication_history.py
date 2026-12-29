"""First public GitHub Pages releases for articles formerly dated by day only.

Source: successful deploy job completed_at, converted to America/New_York.
The first three stories were readable via the homepage before standalone pages.
For the October 11 batch the earlier cancelled deployment is excluded.
Each group links to its job and records the deployed revision.
"""

# Slug -> (original catalogue day, verified release)
RELEASES = {
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/29685944236/job/88190119201
    # 67a1f67d501b11bd8473f459039ed79ccd0fccf7
    "bitcoin-halving-cycles": ("2026-06-28", "2026-07-19T07:53:34-04:00"),
    "fed-policy-2026": ("2026-07-15", "2026-07-19T07:53:34-04:00"),
    "gold-hedge-explainer": ("2026-06-10", "2026-07-19T07:53:34-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30346737973/job/90234714647
    # 2c7376da659d715e9432129f38f97912c4d5d094
    "oil-shock-market-ripple": ("2026-07-28", "2026-07-28T05:29:17-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30491756831/job/90711221805
    # 9329459fd29e5cdf8e8412bde6a37c33cfa9abf1
    "ai-capex-nasdaq-correction": ("2026-07-29", "2026-07-29T17:17:56-04:00"),
    "treasury-yields-spike-2026": ("2026-07-30", "2026-07-29T17:17:56-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30570296279/job/90965131873
    # 700126da278eb775d99c6579059723ce240992d6
    "bitcoin-etf-institutional-adoption": ("2026-08-02", "2026-07-30T14:25:46-04:00"),
    "earnings-beat-miss-explained": ("2026-08-01", "2026-07-30T14:25:46-04:00"),
    "stablecoins-explained-depeg-risk": ("2026-07-31", "2026-07-30T14:25:46-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30706742190/job/91387096125
    # 1f3fdf941e252a2c4ad28ab19b75e0a38d93c830
    "crypto-liquidation-leverage-explained": ("2026-08-03", "2026-08-01T11:49:33-04:00"),
    "eur-usd-rate-differential-explained": ("2026-08-03", "2026-08-01T11:49:33-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30746425904/job/91492738471
    # 92ff15dde36c3ccfd4f76f73b06ba5c095fed90f
    "dollar-cost-averaging-vs-lump-sum": ("2026-08-02", "2026-08-02T07:47:04-04:00"),
    "short-squeeze-mechanics-explained": ("2026-08-02", "2026-08-02T07:47:04-04:00"),
    "vix-fear-index-explained": ("2026-08-02", "2026-08-02T07:47:04-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30800173673/job/91642852602
    # 5caa557cd034a94b4ddb660b6542073e1aa38542
    "correlation-breakdown-diversification": ("2026-08-03", "2026-08-03T05:10:12-04:00"),
    "cpi-inflation-explained": ("2026-08-03", "2026-08-03T05:10:12-04:00"),
    "crypto-taxes-us-explained": ("2026-08-03", "2026-08-03T05:10:12-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30936739743/job/92084804411
    # 9ddfad1f57c9f673630a429db956604eef615d9f
    "options-calls-puts-explained": ("2026-08-04", "2026-08-04T14:03:20-04:00"),
    "prediction-markets-explained": ("2026-08-04", "2026-08-04T14:03:20-04:00"),
    "stock-buybacks-explained": ("2026-08-04", "2026-08-04T14:03:20-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/30990308533/job/92254695730
    # 214b35930865b88fd04b7ec01314a95ea91f5f17
    "insider-selling-explained": ("2026-08-05", "2026-08-05T04:45:37-04:00"),
    "ipo-process-explained": ("2026-08-05", "2026-08-05T04:45:37-04:00"),
    "market-cap-explained": ("2026-08-05", "2026-08-05T04:45:37-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31086457745/job/92567019226
    # ccfb82701020992d72d5570bcdb2101bed33e803
    "mergers-acquisitions-explained": ("2026-08-06", "2026-08-06T04:55:14-04:00"),
    "nonfarm-payrolls-jobs-report-explained": ("2026-08-06", "2026-08-06T04:55:14-04:00"),
    "yield-curve-inversion-recession-signal": ("2026-08-06", "2026-08-06T04:55:14-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31215665399/job/92988579767
    # d9bf8c8588c2155b07168204cce4943b3c3a958c
    "dxy-dollar-index-explained": ("2026-08-07", "2026-08-07T16:24:21-04:00"),
    "etf-creation-redemption-mechanism": ("2026-08-07", "2026-08-07T16:24:21-04:00"),
    "sector-rotation-explained": ("2026-08-07", "2026-08-07T16:24:21-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31302042123/job/93216341566
    # 4e16643c3dfa46c4050a0bfd55cf09b95a4d9cb1
    "analyst-ratings-price-targets-explained": ("2026-08-08", "2026-08-09T03:50:12-04:00"),
    "fed-funds-futures-rate-odds-explained": ("2026-08-08", "2026-08-09T03:50:12-04:00"),
    "fed-independence-structure-explained": ("2026-08-09", "2026-08-09T03:50:12-04:00"),
    "ism-pmi-explained": ("2026-08-08", "2026-08-09T03:50:12-04:00"),
    "put-call-ratio-options-sentiment-explained": ("2026-08-09", "2026-08-09T03:50:12-04:00"),
    "unemployment-rate-u3-u6-participation-explained": ("2026-08-09", "2026-08-09T03:50:12-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31373779005/job/93408484796
    # 38d9e1fbb0f1145d2139329d298856625c8207e8
    "corporate-bonds-explained": ("2026-08-10", "2026-08-10T05:16:56-04:00"),
    "currency-intervention-explained": ("2026-08-10", "2026-08-10T05:16:56-04:00"),
    "money-market-funds-vs-savings-explained": ("2026-08-10", "2026-08-10T05:16:56-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31483546140/job/93753759665
    # 404fc48b8c761a7613eb98a48c8d6f4c874527f5
    "bitcoin-51-percent-attack-forks-explained": ("2026-08-11", "2026-08-11T06:45:15-04:00"),
    "circular-ai-financing-explained": ("2026-08-11", "2026-08-11T06:45:15-04:00"),
    "weekly-jobless-claims-explained": ("2026-08-11", "2026-08-11T06:45:15-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31637002022/job/94249856805
    # 79435bfefd17889bb2722d6589eeb1af3ba8bab1
    "defi-basics-explained": ("2026-08-12", "2026-08-12T16:19:28-04:00"),
    "nfib-small-business-optimism-explained": ("2026-08-12", "2026-08-12T16:19:28-04:00"),
    "private-credit-shadow-banking-explained": ("2026-08-12", "2026-08-12T16:19:28-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31685805473/job/94401578763
    # 9afd99e5fe90a079ecc98c9a83c2c2c14eb2f06b
    "credit-default-swaps-explained": ("2026-08-13", "2026-08-13T05:16:55-04:00"),
    "take-private-leveraged-buyout-explained": ("2026-08-13", "2026-08-13T05:16:55-04:00"),
    "us-budget-deficit-national-debt-explained": ("2026-08-13", "2026-08-13T05:16:55-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31871247932/job/94980153863
    # 53aee1ce18869be82beb523b1c544fead0a4996b
    "bitcoin-mining-economics-explained": ("2026-08-14", "2026-08-15T03:10:31-04:00"),
    "ppi-producer-price-index-explained": ("2026-08-14", "2026-08-15T03:10:31-04:00"),
    "yen-carry-trade-explained": ("2026-08-14", "2026-08-15T03:10:31-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/31939556037/job/95146688263
    # 5302406f28d6ad459e6af71e8ab7351d05cac986
    "consumer-sentiment-index-explained": ("2026-08-15", "2026-08-16T05:38:43-04:00"),
    "secondary-stock-offerings-dilution-explained": ("2026-08-15", "2026-08-16T05:38:43-04:00"),
    "smaller-company-acquiring-bigger-company-explained": ("2026-08-15", "2026-08-16T05:38:43-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32106332359/job/95616512255
    # 18fe8de85657776ac7602c5e4e865935e68503b6
    "13f-filings-explained": ("2026-08-17", "2026-08-18T02:18:34-04:00"),
    "central-bank-policy-divergence-explained": ("2026-08-17", "2026-08-18T02:18:34-04:00"),
    "strategic-petroleum-reserve-explained": ("2026-08-17", "2026-08-18T02:18:34-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32236584600/job/96017955459
    # 84c1b453bc5dce89085f0cf95fa3092126182b7d
    "free-cash-flow-explained": ("2026-08-19", "2026-08-19T05:15:12-04:00"),
    "global-bond-yield-synchronization-explained": ("2026-08-19", "2026-08-19T05:15:12-04:00"),
    "retailer-earnings-consumer-bellwether-explained": ("2026-08-19", "2026-08-19T05:15:12-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32423175345/job/96599523299
    # b45d92eebb45b27a4b91adb1d9369dd688f9563a
    "clarity-act-crypto-legislation-explained": ("2026-08-20", "2026-08-20T18:12:55-04:00"),
    "crack-spread-refining-margins-explained": ("2026-08-20", "2026-08-20T18:12:55-04:00"),
    "treasury-debt-buyback-explained": ("2026-08-20", "2026-08-20T18:12:55-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32528556136/job/96915848177
    # 3226b3fa451a0b1eb083d307027b6bfd94ea6371
    "dollar-reserve-currency-status-explained": ("2026-08-21", "2026-08-21T17:27:47-04:00"),
    "housing-starts-builder-confidence-explained": ("2026-08-21", "2026-08-21T17:27:47-04:00"),
    "tips-inflation-protected-bonds-explained": ("2026-08-21", "2026-08-21T17:27:47-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32573553151/job/97032518287
    # 33157e3c8aca5a6c6d4e495d7847f065e1ae15ac
    "sp500-concentration-risk-explained": ("2026-08-22", "2026-08-22T08:39:30-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32589364732/job/97070652310
    # 861fabf1a69ab9086e361d0ac677a4d21c1d9e1c
    "debt-spiral-r-versus-g-explained": ("2026-08-22", "2026-08-22T13:59:28-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32647106709/job/97212985565
    # 296ffcf6eab4f041229b72cbbb5fc8a1453b79ac
    "jackson-hole-symposium-explained": ("2026-08-23", "2026-08-23T10:59:42-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32674356590/job/97279984534
    # fe048fa0889fa9c697299bbcae86c8c52a671649
    "tariffs-who-actually-pays-explained": ("2026-08-24", "2026-08-23T19:42:11-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32798201215/job/97653820269
    # 092e7d567a762d5d50d67cc50821c919c1629cd6
    "block-trades-dark-pools-explained": ("2026-08-24", "2026-08-24T21:37:06-04:00"),
    "crypto-rally-three-catalysts-explained": ("2026-08-24", "2026-08-24T21:37:06-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32931237106/job/98064010360
    # c8b5960581d480d95d7f6409a301137844d7e664
    "treasury-general-account-liquidity-explained": ("2026-08-25", "2026-08-26T00:44:55-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/32989896550/job/98244907973
    # 270136f04b52e73f373447df1be90325873dfcb2
    "emerging-market-carry-trade-explained": ("2026-08-26", "2026-08-26T12:43:03-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/33133916175/job/98729620198
    # 23bbb2849089fb8df2f7d6192f81755f90f42aca
    "bond-duration-explained": ("2026-08-27", "2026-08-27T21:48:00-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/33258486641/job/99116275345
    # 8e0a4f1ea522cfde22a99024c02b101b58b1710c
    "merger-arbitrage-deal-spread-explained": ("2026-08-28", "2026-08-29T10:47:16-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/33385359171/job/99466748041
    # fa088768071f86e2fc6f52d18e8fb7fa73641e1e
    "prediction-markets-circuit-split-explained": ("2026-08-30", "2026-08-31T07:06:23-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/34203162726/job/101986721063
    # 707a6f49ff4a02f9a95fccfdbd958de600365ac2
    "ai-monetization-gap-explained": ("2026-09-05", "2026-09-08T04:12:42-04:00"),
    "ceo-succession-stock-impact-explained": ("2026-09-05", "2026-09-08T04:12:42-04:00"),
    "second-round-inflation-effects-explained": ("2026-09-05", "2026-09-08T04:12:42-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/37448123957/job/112217982367
    # cd0f83ec8b5472088ecb312b59f1f1ebc9b2597b
    "oil-near-100-inflation-2026": ("2026-10-06", "2026-10-06T06:12:17-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/38175895321/job/114578179142
    # 0a7e752454312f8093312844cf610fdf40db78ec
    "ai-agents-enterprise-roi-2026": ("2026-10-11", "2026-10-11T17:20:14-04:00"),
    "ai-chips-bottlenecks-2026": ("2026-10-11", "2026-10-11T17:20:14-04:00"),
    "ai-data-center-electricity-demand-2026": ("2026-10-11", "2026-10-11T17:20:14-04:00"),
    "small-business-ai-adoption-2026": ("2026-10-11", "2026-10-11T17:20:14-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/38177899472/job/114584161565
    # d013d28e1284e17a57a766126e2074df1984b3f9
    "ai-inference-unit-economics-2026": ("2026-10-12", "2026-10-11T17:49:25-04:00"),
    "ai-search-publisher-economics-2026": ("2026-10-12", "2026-10-11T17:49:25-04:00"),
    "enterprise-ai-data-security-2026": ("2026-10-12", "2026-10-11T17:49:25-04:00"),
    "robotics-ai-factory-roi-2026": ("2026-10-12", "2026-10-11T17:49:25-04:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/43716150285/job/132818216236
    # 565ce2d86c3c2294445ebc80ebefab976ea55dde
    "bitcoin-four-month-low-crypto-liquidations-november-2026": ("2026-11-15", "2026-11-15T07:54:49-05:00"),
    "eba-explores-alternatives-eu-deposit-insurance-cross-border-banking-november-2026": ("2026-11-15", "2026-11-15T07:54:49-05:00"),
    "samsung-ai-data-center-infrastructure-expansion-november-2026": ("2026-11-15", "2026-11-15T07:54:49-05:00"),
    # https://github.com/GlobTechCo/ttn-finans/actions/runs/43840371594/job/133207580511
    # 77020f37c4af267253a706a507dc1e025a6f458d
    "dbs-jpmorgan-tokenised-deposit-cross-border-transfers-2026": ("2026-11-16", "2026-11-16T04:31:36-05:00"),
    "south-korea-crypto-travel-rule-bill-2026": ("2026-11-16", "2026-11-16T04:31:36-05:00"),
    "stark-future-1-2-billion-valuation-150-million-funding-2026": ("2026-11-16", "2026-11-16T04:31:36-05:00"),
}
