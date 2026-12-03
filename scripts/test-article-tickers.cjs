/* Regression coverage for standalone article instruments in all three sections. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const base = process.env.TTN_TEST_BASE || 'http://127.0.0.1:8765/';
const shots = process.env.TTN_SCREENSHOT_DIR || '/tmp/ttn-crypto-browser';
fs.mkdirSync(shots, { recursive: true });
const cases = [
  ['entain-australia-austrac-185-million-aml-settlement-2026', 'LSE:ENT'],
  ['sap-10000-job-cuts-ai-restructuring-2026', 'NYSE:SAP'],
  ['fidelity-chainlink-spot-etf-filing-2026', 'BINANCE:LINKUSDT'],
  ['eu-budget-2028-2034-cuts-digital-tax-november-2026', 'NASDAQ:MSFT'],
  ['bitcoin-reclaims-60000-weekend-rebound-november-21-2026', 'BINANCE:BTCUSDT'],
  ['global-stocks-ai-selloff-9-trillion-november-21-2026', 'FOREXCOM:SPXUSD'],
  ['global-stocks-ai-selloff-9-trillion-november-21-2026', 'NASDAQ:IXIC'],
  ['global-stocks-ai-selloff-9-trillion-november-21-2026', 'TVC:DJI'],
  ['global-stocks-ai-selloff-9-trillion-november-21-2026', 'TVC:US10Y'],
  ['global-stocks-ai-selloff-9-trillion-november-21-2026', 'TVC:GOLD'],
  ['bitcoin-two-year-low-55830-ai-market-selloff-november-21-2026', 'BINANCE:BTCUSDT'],
  ['bitcoin-two-year-low-55830-ai-market-selloff-november-21-2026', 'BINANCE:ETHUSDT'],
  ['brazil-election-lula-etf-real-selloff-2026', 'AMEX:EWZ'],
  ['meta-95-billion-equity-ai-financing-2026', 'NASDAQ:AMD'],
  ['meta-95-billion-equity-ai-financing-2026', 'NASDAQ:META'],
  ['bitcoin-80000-fed-week-october-26-2026', 'BINANCE:BTCUSDT'],
  ['eqt-range-resources-stock-merger-2026', 'NYSE:EQT'],
  ['eqt-range-resources-stock-merger-2026', 'NYSE:RRC'],
  ['aviva-sterling-tokenised-fund-xrp-ledger-2026', 'BITSTAMP:XRPUSD'],
  ['nextdc-ceo-incentives-m3-power-delay-2026', 'ASX:NXT'],
  ['bloom-trading-bot-wallet-losses-reimbursement-2026', 'COINBASE:SOLUSD'],
  ['microsoft-agensh-open-source-ai-agents-2026', 'NASDAQ:MSFT'],
  ['bitcoin-weekend-rebound-80000-october-25-2026', 'BINANCE:BTCUSDT'],
  ['audi-georgia-4-billion-us-plant-2026', 'OTC:VWAGY'],
  ['uk-ai-biosecurity-lab-funding-2026', 'NASDAQ:GOOGL'],
  ['south-korea-crypto-tax-delay-proposal-2026', 'BINANCE:BTCUSDT'],
  ['ubs-swiss-jobs-capital-rules-warning-2026', 'NYSE:UBS'],
  ['meta-interactiveworld-ai-glasses-benchmark-2026', 'NASDAQ:META'],
  ['meta-interactiveworld-ai-glasses-benchmark-2026', 'NASDAQ:NVDA'],
  ['block-dessa-speech-ai-research-preview-2026', 'NYSE:XYZ'],
  ['block-dessa-speech-ai-research-preview-2026', 'NASDAQ:AAPL'],
  ['electrum-483-bitcoin-wallet-security-update-2026', 'BINANCE:BTCUSDT'],
  ['tether-mdk-mining-industry-backing-october-2026', 'BINANCE:BTCUSDT'],
  ['aws-capacity-2027-jassy-october-2026', 'NASDAQ:AMZN'],
  ['etherfi-zeal-assets-wallet-migration-october-2026', 'BINANCE:ETHUSDT'],
  ['etherfi-zeal-assets-wallet-migration-october-2026', 'NYSE:V'],
  ['slb-q3-2026-revenue-middle-east-recovery', 'NYSE:SLB'],
  ['pathos-ai-237-million-bms-tempus-2026', 'NYSE:BMY'],
  ['pathos-ai-237-million-bms-tempus-2026', 'NASDAQ:TEM'],
  ['initia-network-halt-security-incident-october-2026', 'BINANCE:INITUSDT'],
  ['iphone-duo-retail-launch-october-23-2026', 'NASDAQ:AAPL'],
  ['iphone-duo-retail-launch-october-23-2026', 'NASDAQ:MSFT'],
  ['phantom-kalshi-us-launch-october-2026', 'COINBASE:SOLUSD'],
  ['amex-q3-2026-profit-workforce-cut', 'NYSE:AXP'],
  ['spacex-80000-cell-sites-wireless-talks-2026', 'NASDAQ:SPCX'],
  ['spacex-80000-cell-sites-wireless-talks-2026', 'NYSE:CCI'],
  ['bloom-mas-malaysia-thailand-ripple-visa-2026', 'NYSE:MA'],
  ['softbank-emergency-alerts-php-security-october-2026', 'OTC:SOBKY'],
  ['hsbc-redcoin-payme-launch-october-2026', 'NYSE:HSBC'],
  ['uber-chatgpt-work-rollout-october-2026', 'NYSE:UBER'],
  ['sofi-earn-tokenized-deposit-october-2026', 'NASDAQ:SOFI'],
  ['fireblocks-denies-visa-acquisition-talks-october-2026', 'NYSE:V'],
  ['lockheed-f35-framework-850-jets-october-2026', 'NYSE:LMT'],
  ['ethereum-decoupled-consensus-finality-proposal-2026', 'BINANCE:ETHUSDT'],
  ['coinbase-ireland-safeguarding-fine-october-2026', 'NASDAQ:COIN'],
  ['spotify-q3-2026-subscribers-ai-spending', 'NYSE:SPOT'],
  ['honeywell-q3-2026-automation-outlook', 'NASDAQ:HON'],
  ['barclays-q3-2026-profit-share-buyback', 'NYSE:BCS'],
  ['nokia-q3-2026-ai-cloud-network-orders', 'NYSE:NOK'],
  ['grayscale-in-kind-crypto-subscriptions-october-2026', 'BITSTAMP:XRPUSD'],
  ['us-oil-inventories-eia-october-21-2026', 'TVC:USOIL'],
  ['us-oil-inventories-eia-october-21-2026', 'FX:UKOIL'],
  ['solana-alpenglow-mainnet-october-2026', 'COINBASE:SOLUSD'],
  ['randstad-q3-2026-staffing-recovery', 'EURONEXT:RAND'],
  ['nvidia-dsx-europe-power-cooling-october-2026', 'NASDAQ:NVDA'],
  ['wall-street-close-october-19-2026-ai-rebound', 'FOREXCOM:SPXUSD'],
  ['micron-taichung-union-agreement-october-2026', 'NASDAQ:MU'],
  ['ai-stocks-oil-110-premarket-october-20-2026', 'FX:UKOIL'],
  ['bitcoin-rebound-etf-outflows-october-19-2026', 'BINANCE:BTCUSDT'],
  ['cosmos-hub-restarts-emergency-security-halt-disclosure-2026', 'BINANCE:ATOMUSDT'],
  ['nvidia-expands-open-ai-strategy-nemotron-4-enterprise-agents-2026', 'NASDAQ:MSFT'],
  ['nvidia-expands-open-ai-strategy-nemotron-4-enterprise-agents-2026', 'NASDAQ:NVDA'],
  ['oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026', 'FX:UKOIL'],
  ['oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026', 'TVC:USOIL'],
  ['oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026', 'TVC:UKOIL'],
  ['chinese-automakers-uk-market-share-2027', 'HKEX:1211'],
  ['chinese-automakers-uk-market-share-2027', 'NYSE:F'],
  ['waymo-amd-autonomous-driving-chips-partnership-2026', 'NASDAQ:AMD'],
  ['waymo-amd-autonomous-driving-chips-partnership-2026', 'NASDAQ:GOOGL'],
  ['waymo-amd-autonomous-driving-chips-partnership-2026', 'NASDAQ:NVDA'],
  ['jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026', 'CRYPTOCAP:USDT'],
  ['jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026', 'CRYPTOCAP:USDC'],
  ['us-dollar-21-month-high-fed-rate-expectations-december-2026', 'TVC:DXY'],
  ['amazon-ergo-ai-model-trainium3sr-aws-chip-strategy', 'NASDAQ:AMZN'],
  ['xrp-ledger-lending-protocol-delay-security-review-december-2026', 'BITSTAMP:XRPUSD'],
];
(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    for (const mobile of [false, true]) for (const theme of ['light', 'dark']) {
      const name = (mobile ? 'mobile' : 'desktop') + '-' + theme;
      const context = await browser.newContext({
        viewport: mobile ? { width: 390, height: 844 } : { width: 1440, height: 1000 },
        isMobile: mobile, hasTouch: mobile, colorScheme: theme,
      });
      await context.addInitScript(t => localStorage.setItem('ttn-theme', t), theme);
      // Isolate the integration from third-party availability. Live provider
      // rendering is checked separately after deployment.
      await context.route('https://s3.tradingview.com/tv.js', route => route.fulfill({
        contentType: 'application/javascript',
        body: 'window.TradingView={widget:function(o){const d=document.createElement("div");d.setAttribute("data-chart-symbol",o.symbol);d.textContent=o.symbol;document.getElementById(o.container_id).appendChild(d);}};',
      }));
      const page = await context.newPage();
      const errors = []; page.on('pageerror', e => errors.push(e.message));
      const latestArticles = new Set([
        'entain-australia-austrac-185-million-aml-settlement-2026',
        'sap-10000-job-cuts-ai-restructuring-2026',
        'fidelity-chainlink-spot-etf-filing-2026',
        'oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026',
        'nvidia-expands-open-ai-strategy-nemotron-4-enterprise-agents-2026',
        'cosmos-hub-restarts-emergency-security-halt-disclosure-2026',
        'chinese-automakers-uk-market-share-2027',
        'waymo-amd-autonomous-driving-chips-partnership-2026',
        'jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026',
        'us-dollar-21-month-high-fed-rate-expectations-december-2026',
        'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
        'xrp-ledger-lending-protocol-delay-security-review-december-2026',
      ]);
      // Exercise the full legacy ticker catalogue once on desktop/light, and
      // recheck the three latest articles in every desktop/mobile theme.
      const viewportCases = (!mobile && theme === 'light')
        ? cases
        : cases.filter(([id]) => latestArticles.has(id));
      for (const [id, symbol] of viewportCases) {
        await page.goto(base + id + '.html', { waitUntil: 'domcontentloaded' });
        if ([
          'oil-surges-tanker-attacks-strait-of-hormuz-supply-fears-december-2026',
          'nvidia-expands-open-ai-strategy-nemotron-4-enterprise-agents-2026',
          'cosmos-hub-restarts-emergency-security-halt-disclosure-2026',
          'chinese-automakers-uk-market-share-2027',
          'waymo-amd-autonomous-driving-chips-partnership-2026',
          'jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026',
        ].includes(id)) {
          const layout = await page.locator('main.static-page').evaluate(main => {
            const heading = main.querySelector('h1').getBoundingClientRect();
            const hero = main.querySelector('figure.ttn-editorial-figure').getBoundingClientRect();
            const container = main.getBoundingClientRect();
            return { display: getComputedStyle(main).display, headingBottom: heading.bottom, heroTop: hero.top,
              heroLeft: hero.left, heroRight: hero.right, containerLeft: container.left, containerRight: container.right };
          });
          assert.equal(layout.display, 'block', id + ': article must use a single-column page flow');
          assert(layout.heroTop > layout.headingBottom, id + ': cover must follow the headline vertically');
          assert(layout.heroLeft >= layout.containerLeft && layout.heroRight <= layout.containerRight + 1,
            id + ': cover must remain inside the article column');
        }
        const control = page.locator('.static-page .article-ticker-tag[data-tv="' + symbol + '"]');
        await control.waitFor();
        if ([
          'chinese-automakers-uk-market-share-2027',
          'waymo-amd-autonomous-driving-chips-partnership-2026',
          'jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026',
        ].includes(id)) {
          const audit = await page.evaluate(() => {
            const body = document.querySelector('.article-body');
            const paragraphs = [...body.querySelectorAll(':scope > p')].map(p => p.innerText.trim());
            const words = paragraphs.reduce((n, p) => n + p.split(/\s+/).filter(Boolean).length, 0);
            const sentences = paragraphs.flatMap(p => p.split(/(?<=[.!?])\s+(?=[A-Z0-9“"‘])/));
            const maxSentenceWords = Math.max(...sentences.map(s => s.trim().split(/\s+/).filter(Boolean).length));
            const first = body.querySelector(':scope > p');
            const style = getComputedStyle(first);
            const schema = JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent);
            const deckWords = document.querySelector('.article-dek').innerText.trim().split(/\s+/).length;
            return {
              words, maxSentenceWords, deckWords, schemaWords: schema.wordCount,
              textIndent: style.textIndent, marginLeft: style.marginLeft, paddingLeft: style.paddingLeft,
              leadingWhitespace: first.textContent !== first.textContent.trimStart(),
              related: document.querySelectorAll('aside.editorial-related').length,
              legacyRelated: document.querySelectorAll('aside.related-reading').length,
              tickerAfterLastParagraph: body.querySelector(':scope > p:last-of-type')?.nextElementSibling?.classList.contains('article-tickers') || false,
              titleLength: document.title.length
            };
          });
          assert(audit.words >= 700 && audit.words <= 900, id + ': article word count outside 700-900');
          assert.equal(audit.schemaWords, audit.words, id + ': JSON-LD wordCount mismatch');
          assert(audit.deckWords >= 15 && audit.deckWords <= 18, id + ': deck must contain 15-18 words');
          assert(audit.maxSentenceWords <= 30, id + ': sentence exceeds 30 words');
          assert.equal(audit.textIndent, '0px', id + ': paragraph first-line indent must be zero');
          assert.equal(audit.marginLeft, '0px', id + ': paragraph left margin must be zero');
          assert.equal(audit.paddingLeft, '0px', id + ': paragraph left padding must be zero');
          assert.equal(audit.leadingWhitespace, false, id + ': paragraph begins with whitespace');
          assert.equal(audit.related, 1, id + ': expected one related-reading block');
          assert.equal(audit.legacyRelated, 0, id + ': duplicate legacy related block remains');
          assert.equal(audit.tickerAfterLastParagraph, true, id + ': ticker must immediately follow article text');
          assert(audit.titleLength <= 65, id + ': SEO title exceeds 65 characters');
        }
        if ([
          'entain-australia-austrac-185-million-aml-settlement-2026',
          'sap-10000-job-cuts-ai-restructuring-2026',
          'fidelity-chainlink-spot-etf-filing-2026',
          'chinese-automakers-uk-market-share-2027',
          'waymo-amd-autonomous-driving-chips-partnership-2026',
          'jamaica-stablecoin-off-ramp-jam-dex-regulation-2026',
          'us-dollar-21-month-high-fed-rate-expectations-december-2026',
          'amazon-ergo-ai-model-trainium3sr-aws-chip-strategy',
          'xrp-ledger-lending-protocol-delay-security-review-december-2026',
        ].includes(id)) {
          const lastParagraph = page.locator('.article-body > p').last();
          assert(await lastParagraph.evaluate(p => p.nextElementSibling?.classList.contains('article-tickers')),
            id + ': TradingView must immediately follow the final article paragraph');
        }
        assert.equal(new URL(await control.getAttribute('href')).searchParams.get('symbol'), symbol);
        await control.scrollIntoViewIfNeeded();
        assert(await control.evaluate(e => e.getBoundingClientRect().top > 300), 'Start at article-end control');
        await control.click();
        await page.locator('#tv-chart-container [data-chart-symbol="' + symbol + '"]').waitFor();
        assert(await page.locator('#chart-panel').isVisible());
        await page.waitForFunction(() => {
          const r = document.getElementById('chart-panel').getBoundingClientRect();
          return r.top >= 0 && r.top < 120 && r.bottom <= innerHeight;
        });
        assert((await page.locator('#chart-panel-title').innerText()).includes(symbol));
        await page.keyboard.press('Escape');
        assert(await page.locator('#chart-panel').isHidden());
        assert(await control.evaluate(e => e === document.activeElement));
        await control.press('Enter');
        assert(await page.locator('#chart-panel').isVisible());
        await page.getByRole('button', { name: 'Close chart', exact: true }).click();
        await control.press('Space');
        assert(await page.locator('#chart-panel').isVisible());
        await page.keyboard.press('Escape');
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
        if (id.startsWith('micron-')) {
          await control.scrollIntoViewIfNeeded();
          await page.screenshot({ path: path.join(shots, name + '-article-tickers.png') });
        }
      }
      for (const slug of [
        'eu-budget-2028-2034-cuts-digital-tax-november-2026',
        'eu-indonesia-trade-agreement-european-exporters-2026',
        'bitcoin-reclaims-60000-weekend-rebound-november-21-2026',
      ]) {
        await page.goto(base + slug + '.html');
        assert.equal(await page.locator('footer').count(), 1, slug + ': exactly one footer');
        assert(await page.locator('main').evaluate(main => {
          const footer = document.querySelector('footer');
          return !!footer && !!(main.compareDocumentPosition(footer) & Node.DOCUMENT_POSITION_FOLLOWING);
        }), slug + ': footer must follow main');
      }
      await page.goto(base + 'eu-indonesia-trade-agreement-european-exporters-2026.html');
      assert.equal(await page.locator('.article-ticker-tag').count(), 0, 'EU-Indonesia article has no company/instrument ticker');
      await page.goto(base + 'trump-data-center-tax-threat-ai-infrastructure-november-21-2026.html');
      assert.equal(await page.locator('.article-ticker-tag').count(), 0, 'Tech & AI article should not invent unrelated tickers');
      // Gold Coast is a destination, not a mention of the gold instrument.
      await page.goto(base + 'western-sydney-airport-passenger-opening-2026.html');
      assert.equal(await page.locator('.article-ticker-tag').count(), 0);
      // NSE licenses do not allow this symbol in the embedded widget. Keep
      // a working native provider link instead of opening an invalid chart.
      await page.goto(base + 'kotak-q2-2027-profit-margin-pressure.html');
      const external = page.getByRole('link', { name: 'KOTAKBANK · View NSE chart on TradingView ↗', exact: true });
      assert.equal(new URL(await external.getAttribute('href')).searchParams.get('symbol'), 'NSE:KOTAKBANK');
      assert.equal(await external.getAttribute('target'), '_blank');
      assert.equal(await external.getAttribute('role'), null);
      assert.equal(await page.locator('#chart-panel').count(), 0);
      // NSE:TATACOMM is available on the native provider page, not its embed.
      await page.goto(base + 'tata-communications-ai-fiber-network-india-2026.html');
      const tata = page.getByRole('link', { name: 'TATACOMM · View NSE chart on TradingView ↗', exact: true });
      assert.equal(new URL(await tata.getAttribute('href')).searchParams.get('symbol'), 'NSE:TATACOMM');
      assert.equal(await tata.getAttribute('target'), '_blank');
      assert.equal(await tata.getAttribute('role'), null);
      assert.equal(await page.locator('#chart-panel').count(), 0);
      await page.goto(base + 'bitcoin-two-year-low-55830-ai-market-selloff-november-21-2026.html');
      // A second instrument must replace the first chart rather than keep a stale symbol.
      await page.locator('.article-ticker-tag[data-tv="BINANCE:BTCUSDT"]').click();
      await page.locator('#tv-chart-container [data-chart-symbol="BINANCE:BTCUSDT"]').waitFor();
      await page.locator('.article-ticker-tag[data-tv="BINANCE:ETHUSDT"]').click();
      await page.locator('#tv-chart-container [data-chart-symbol="BINANCE:ETHUSDT"]').waitFor();
      assert.deepEqual(errors, [], name + ' article JavaScript errors');
      await context.close();
      console.log('PASS:', name, 'Analysis/Tech/Crypto ticker activation, symbol switching, keyboard, focus and layout');
    }
    const nojs = await browser.newContext({ javaScriptEnabled: false });
    const page = await nojs.newPage();
    await page.goto(base + cases.find(([, symbol]) => symbol === 'NASDAQ:MU')[0] + '.html');
    assert.equal(new URL(await page.locator('.article-ticker-tag[data-tv="NASDAQ:MU"]').getAttribute('href')).searchParams.get('symbol'), 'NASDAQ:MU');
    assert(await page.locator('.editorial-body').isVisible());
    await nojs.close();
    const blocked = await browser.newContext();
    await blocked.route(/tradingview/, route => route.abort());
    const b = await blocked.newPage();
    await b.goto(base + cases.find(([, symbol]) => symbol === 'NASDAQ:MU')[0] + '.html');
    await b.locator('.article-ticker-tag[data-tv="NASDAQ:MU"]').click();
    await b.getByText('TradingView could not be loaded.', { exact: false }).waitFor();
    assert(await b.locator('.editorial-body').isVisible());
    await blocked.close();
    console.log('PASS: standalone no-JavaScript link and blocked-provider reading fallback');
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
