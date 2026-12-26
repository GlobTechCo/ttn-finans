/**
 * TTN — news module
 * Aggregates real RSS feeds (via rss2json.com) plus Finnhub, shows
 * headline + short excerpt FROM THE SOURCE + a link to the original.
 * No automatic "rewriting" — aggregation with attribution only.
 */
const TTNNews = (() => {

  // Bound both response headers and JSON body parsing; a stalled provider
  // must not leave its consumer waiting indefinitely.
  async function fetchJSON(url, options = {}) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);
    try {
      const response = await fetch(url, { ...options, signal: controller.signal });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return await response.json();
    } finally { clearTimeout(timer); }
  }

  let allItems = [];
  let itemsIndex = {}; // link -> item, used to open the in-site modal
  const tickerPriceCache = {}; // label -> changePct (number) | null

  async function resolveTickerPrices(items) {
    const needed = new Map(); // label -> dictionary entry
    items.forEach((item) => {
      detectTickers(`${escapeAttr(item.title)} ${item.desc}`).forEach((entry) => {
        if (!(entry.label in tickerPriceCache) && !needed.has(entry.label)) {
          needed.set(entry.label, entry);
        }
      });
    });
    if (!needed.size) return;

    const coingeckoIds = [];
    const finnhubEntries = [];

    needed.forEach((entry, label) => {
      if (entry.trackedId) {
        const pct = typeof TTNTickers !== "undefined" ? TTNTickers.getChangePct(entry.trackedId) : null;
        tickerPriceCache[label] = pct;
      } else if (entry.coingeckoId) {
        coingeckoIds.push(entry);
      } else if (TTN_CONFIG.FINNHUB_KEY) {
        finnhubEntries.push(entry);
      } else {
        tickerPriceCache[label] = null; // no data source available — chip shows without %
      }
    });

    if (coingeckoIds.length) {
      try {
        const ids = coingeckoIds.map((e) => e.coingeckoId).join(",");
        const data = await fetchJSON(
          `https://api.coingecko.com/api/v3/simple/price?ids=${ids}&vs_currencies=usd&include_24hr_change=true`
        );
        coingeckoIds.forEach((e) => {
          tickerPriceCache[e.label] = data[e.coingeckoId]?.usd_24h_change ?? null;
        });
      } catch (e) {
        coingeckoIds.forEach((e) => (tickerPriceCache[e.label] = null));
      }
    }

    if (finnhubEntries.length) {
      const symbol = (tv) => tv.split(":")[1]?.replace(".", "-") || tv;
      await Promise.all(
        finnhubEntries.slice(0, 8).map(async (e) => {
          try {
            const data = await fetchJSON(
              `https://finnhub.io/api/v1/quote?symbol=${encodeURIComponent(symbol(e.tvSymbol))}&token=${TTN_CONFIG.FINNHUB_KEY}`
            );
            tickerPriceCache[e.label] = typeof data.dp === "number" ? data.dp : null;
          } catch (err) {
            tickerPriceCache[e.label] = null;
          }
        })
      );
    }
  }

  function ensureModal() {
    let modal = document.getElementById("news-modal");
    if (modal) return modal;
    modal = document.createElement("div");
    modal.id = "news-modal";
    modal.className = "news-modal";
    modal.innerHTML = `
      <div class="news-modal-overlay" id="news-modal-overlay"></div>
      <div class="news-modal-panel">
        <button class="news-modal-close" id="news-modal-close" aria-label="Close">×</button>
        <div id="news-modal-body"></div>
      </div>`;
    document.body.appendChild(modal);
    // All three ways of dismissing the modal (X button, tapping the overlay,
    // Escape key) go through history.back() rather than closing directly.
    // That keeps a single source of truth: the modal is only ever actually
    // hidden by the popstate handler below, so the phone's physical/browser
    // back button behaves exactly the same as tapping X — it reveals the
    // homepage underneath instead of navigating to whatever page happened
    // to be earlier in browser history.
    modal.querySelector("#news-modal-overlay").addEventListener("click", requestClose);
    modal.querySelector("#news-modal-close").addEventListener("click", requestClose);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modal.classList.contains("open")) requestClose();
    });
    window.addEventListener("popstate", (e) => {
      hideModal();
    });
    return modal;
  }

  function requestClose() {
    // Pops the history entry pushed when the modal opened; the popstate
    // listener above then actually hides the modal. As a safety net, if
    // popstate doesn't fire quickly (some in-app/embedded browsers have
    // limited history support), we force-close directly so the X button
    // never gets stuck as the only way out.
    const modal = document.getElementById("news-modal");
    history.back();
    setTimeout(() => {
      if (modal && modal.classList.contains("open")) hideModal();
    }, 350);
  }

  function hideModal() {
    const modal = document.getElementById("news-modal");
    if (modal) modal.classList.remove("open");
    document.body.classList.remove("modal-open");
  }

  function showModal() {
    const modal = document.getElementById("news-modal");
    if (!modal.classList.contains("open")) {
      history.pushState({ ttnModal: true }, "", location.href);
    }
    modal.classList.add("open");
    document.body.classList.add("modal-open");
  }

  function openModal(link) {
    const item = itemsIndex[link];
    if (!item) return;
    const modal = ensureModal();
    const hasDesc = item.desc && item.desc.trim().length > 0;
    document.getElementById("news-modal-body").innerHTML = `
      ${thumbHtml(item, "lg")}
      <div class="news-modal-meta"><span class="source">${escapeAttr(item.source)}</span> · ${timeAgo(item.pubDate)}</div>
      <h2>${escapeAttr(item.title)}</h2>
      ${hasDesc ? `<p>${escapeAttr(item.desc)}${item.desc.length >= 220 ? "…" : ""}</p>` : `<p style="color:var(--text-dim);">${escapeAttr(item.source)} didn't include a preview for this story.</p>`}
      ${tickerTagsHtml(item)}
      <p class="news-modal-note">We show the original headline and a short excerpt with full attribution. The complete article stays on the publisher's own site, in line with copyright and licensing terms.</p>
      <a href="${escapeAttr(item.link)}" target="_blank" rel="noopener" class="news-modal-source-link">Read full article on ${escapeAttr(item.source)} →</a>
    `;
    attachTagHandlers(modal);
    attachThumbFallbacks(modal);
    showModal();
  }

  function stripHtml(html) {
    const tmp = document.createElement("div");
    tmp.innerHTML = html || "";
    return (tmp.textContent || tmp.innerText || "").trim();
  }

  // Safely escape text for use inside an HTML attribute (e.g. alt="...").
  // Needed because headline titles can contain quotes or & that would
  // otherwise break out of the attribute.
  function escapeAttr(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/"/g, "&quot;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function extractFirstImage(html) {
    if (!html) return null;
    const tmp = document.createElement("div");
    tmp.innerHTML = html;
    const img = tmp.querySelector("img");
    return img?.getAttribute("src") || null;
  }

  function detectTickers(text) {
    const lower = text.toLowerCase();
    const found = [];
    TTN_CONFIG.TICKER_DICTIONARY.forEach((entry) => {
      const hit = entry.match.some((kw) => lower.includes(kw));
      if (hit && !found.some((f) => f.label === entry.label)) {
        found.push(entry);
      }
    });
    return found.slice(0, 5);
  }

  function timeAgo(dateStr) {
    const diffMs = Date.now() - new Date(dateStr).getTime();
    const mins = Math.floor(diffMs / 60000);
    if (mins < 60) return `${mins} min ago`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24) return `${hrs} hr ago`;
    return `${Math.floor(hrs / 24)} d ago`;
  }

  // GitHub collects the original RSS sources without depending on a
  // browser-side conversion proxy. Read the current snapshot and the last
  // deployed copy independently, so either can survive a temporary outage.
  const SNAPSHOT_MAX_AGE = 6 * 60 * 60 * 1000;
  function newsItems(data) {
    if (!Array.isArray(data)) return [];
    const cutoff = Date.now() - 48 * 60 * 60 * 1000;
    return data.filter(item => item && typeof item.title === "string" &&
      typeof item.link === "string" && /^https?:\/\//i.test(item.link) &&
      typeof item.source === "string" && Number.isFinite(Date.parse(item.pubDate)) &&
      Date.parse(item.pubDate) >= cutoff && Date.parse(item.pubDate) <= Date.now() + 900000)
      .map(item => ({title: stripHtml(item.title), desc: stripHtml(item.desc || "").slice(0,220),
        link:item.link, image:typeof item.image === "string" && /^https?:\/\//i.test(item.image) ? item.image : null,
        pubDate:item.pubDate, source:stripHtml(item.source)}));
  }

  async function fetchSnapshot(url) {
    try {
      const data = await fetchJSON(url, {cache:"no-cache"});
      const generated = Date.parse(data.generatedAt);
      if (data.version !== 1 || !Number.isFinite(generated) ||
          Date.now() - generated > SNAPSHOT_MAX_AGE || generated > Date.now() + 900000) return [];
      return newsItems(data.items);
    } catch (_) { return []; }
  }

  async function fetchDirectFeed(feed) {
    // Only feeds that explicitly allow cross-origin browser reads belong
    // here. Other sources arrive in the server-collected snapshot.
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(),8000);
    try {
      const response = await fetch(feed.url,{signal:controller.signal});
      if (!response.ok) throw new Error("RSS unavailable");
      const xml = new DOMParser().parseFromString(await response.text(),"application/xml");
      if (xml.querySelector("parsererror")) return [];
      return newsItems([...xml.querySelectorAll("item")].slice(0,25).map(item => ({
        title:item.querySelector("title")?.textContent || "",
        desc:item.querySelector("description")?.textContent || "",
        link:item.querySelector("link")?.textContent || "",
        image:[...item.getElementsByTagName("*")].find(node =>
          ["thumbnail","content","enclosure"].includes(node.localName) &&
          (node.getAttribute("type") || "").startsWith("image/"))?.getAttribute("url") || null,
        pubDate:item.querySelector("pubDate")?.textContent || "",
        source:feed.name,
      })));
    } catch (_) { return []; }
    finally {clearTimeout(timer);}
  }

  async function fetchFinnhub() {
    if (!TTN_CONFIG.FINNHUB_KEY) return [];
    try {
      const data = await fetchJSON(
        `https://finnhub.io/api/v1/news?category=general&token=${TTN_CONFIG.FINNHUB_KEY}`
      );
      if (!Array.isArray(data)) return [];
      return data.slice(0, 25).map((item) => ({
        title: item.headline,
        desc: stripHtml(item.summary || "").slice(0, 220),
        link: item.url,
        image: item.image || null,
        pubDate: new Date(item.datetime * 1000).toISOString(),
        source: item.source ? `Finnhub · ${escapeAttr(item.source)}` : "Finnhub",
      }));
    } catch (e) {
      return [];
    }
  }

  async function fetchCurrents() {
    if (!TTN_CONFIG.CURRENTS_KEY) return [];
    try {
      const data = await fetchJSON(
        `https://api.currentsapi.services/v1/search?category=economy_business_finance&language=en&page_size=25`,
        { headers: { Authorization: TTN_CONFIG.CURRENTS_KEY } }
      );
      if (!Array.isArray(data.news)) return [];
      return data.news.map((item) => ({
        title: item.title,
        desc: stripHtml(item.description || "").slice(0, 220),
        link: item.url,
        image: item.image && item.image !== "None" ? item.image : null,
        pubDate: item.published,
        source: "Currents",
      }));
    } catch (e) {
      return [];
    }
  }

  async function fetchApitube() {
    if (!TTN_CONFIG.APITUBE_KEY) return [];
    try {
      const data = await fetchJSON(
        `https://api.apitube.io/v1/news/everything?title=stocks,markets,crypto,economy&language.code=en&per_page=25`,
        { headers: { "X-API-Key": TTN_CONFIG.APITUBE_KEY } }
      );
      const results = data.results || data.articles || [];
      if (!Array.isArray(results)) return [];
      return results.map((item) => ({
        title: item.title,
        desc: stripHtml(item.description || item.summary || "").slice(0, 220),
        link: item.href || item.url || item.link,
        // APITube's exact image field wasn't fully confirmed against a live
        // response when this was written — checking a few likely names so
        // this degrades gracefully to the icon fallback rather than break.
        image: item.image?.url || item.image || item.media?.thumbnail || null,
        pubDate: item.published_at || item.publishedAt || item.date,
        source: item.source?.name ? `APITube · ${item.source.name}` : "APITube",
      }));
    } catch (e) {
      return [];
    }
  }

  function tickerTagsHtml(item) {
    const tickers = detectTickers(`${escapeAttr(item.title)} ${item.desc}`);
    if (!tickers.length) return "";
    return `<div class="article-tickers">${tickers
      .map((t) => {
        const pct = t.trackedId ? (typeof TTNTickers !== "undefined" ? TTNTickers.getChangePct(t.trackedId) : null) : tickerPriceCache[t.label];
        const pctHtml =
          typeof pct === "number"
            ? `<span class="${pct >= 0 ? "up" : "down"}">${pct >= 0 ? "+" : ""}${pct.toFixed(2)}%</span>`
            : "";
        return `<span class="article-ticker-tag" data-tv="${t.tvSymbol}" data-label="${t.label}"><b>${t.label}</b>${pctHtml}</span>`;
      })
      .join("")}</div>`;
  }

  const TREND_ICON = `<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,0.8)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><polyline points="3,17 9,11 13,15 21,5"/><polyline points="15,5 21,5 21,11"/></svg>`;

  function categoryFor(item) {
    const tickers = detectTickers(`${escapeAttr(item.title)} ${item.desc}`);
    if (!tickers.length) return "general";
    const sym = tickers[0].tvSymbol;
    if (sym.startsWith("BINANCE:")) return "crypto";
    if (sym.startsWith("FX:")) return "forex";
    if (sym === "TVC:GOLD" || sym === "TVC:USOIL") return "gold";
    return "stocks";
  }

  const categoryPhotoCache = {}; // category -> array of photo URLs

  async function resolveCategoryPhotos(categories) {
    if (!TTN_CONFIG.PEXELS_KEY) return;
    const needed = [...new Set(categories)].filter((c) => !(c in categoryPhotoCache));
    if (!needed.length) return;
    await Promise.all(
      needed.map(async (category) => {
        const query = TTN_CONFIG.CATEGORY_PHOTO_QUERIES[category] || TTN_CONFIG.CATEGORY_PHOTO_QUERIES.general;
        try {
          const data = await fetchJSON(
            `https://api.pexels.com/v1/search?query=${encodeURIComponent(query)}&per_page=24&orientation=landscape`,
            { headers: { Authorization: TTN_CONFIG.PEXELS_KEY } }
          );
          const urls = (data.photos || []).map((p) => p.src?.medium).filter(Boolean);
          categoryPhotoCache[category] = urls.length ? urls : null;
        } catch (e) {
          categoryPhotoCache[category] = null;
        }
      })
    );
  }

  // Simple stable hash so the same item always picks the same photo from
  // the pool (no flicker on re-render) while different items spread out
  // across the available photos instead of all sharing photo #1.
  function stableIndex(key, poolSize) {
    let hash = 0;
    for (let i = 0; i < key.length; i++) {
      hash = (hash * 31 + key.charCodeAt(i)) >>> 0;
    }
    return hash % poolSize;
  }

  function pickCategoryPhoto(category, key) {
    const pool = categoryPhotoCache[category];
    if (!pool || !pool.length) return null;
    return pool[stableIndex(key, pool.length)];
  }

  function thumbHtml(item, size) {
    const cls = size === "lg" ? "featured-img" : "news-item-thumb";
    const category = categoryFor(item);
    if (item.image) {
      // No inline onerror attribute here on purpose — the SVG's own quote
      // characters would break out of a quoted HTML attribute. Instead we
      // mark the img with data attributes and wire up error handling in
      // JS after it's inserted (see attachThumbFallbacks).
      return `<img class="${cls}" src="${escapeAttr(item.image)}" alt="${escapeAttr(item.title)}" ${size === "lg" ? 'loading="eager" fetchpriority="high"' : 'loading="lazy"'} data-thumb-fallback="1" data-thumb-size="${size}" data-thumb-category="${category}">`;
    }
    // Source gave us no photo — use a relevant Pexels stock photo if we
    // have one cached for this category, so cards rarely show a plain icon.
    const categoryPhoto = pickCategoryPhoto(category, item.link || item.title || "");
    if (categoryPhoto) {
      return `<img class="${cls}" src="${categoryPhoto}" alt="${escapeAttr(item.title)}" ${size === "lg" ? 'loading="eager" fetchpriority="high"' : 'loading="lazy"'} data-thumb-fallback="1" data-thumb-size="${size}" data-thumb-category="${category}">`;
    }
    const fallbackCls = size === "lg" ? "featured-img" : "news-item-thumb-fallback";
    return `<div class="${fallbackCls} thumb-${category}">${TREND_ICON}</div>`;
  }

  function attachThumbFallbacks(root) {
    root.querySelectorAll("img[data-thumb-fallback]").forEach((img) => {
      img.addEventListener(
        "error",
        () => {
          const fallbackCls = img.dataset.thumbSize === "lg" ? "featured-img" : "news-item-thumb-fallback";
          const div = document.createElement("div");
          div.className = `${fallbackCls} thumb-${img.dataset.thumbCategory}`;
          div.innerHTML = TREND_ICON;
          img.replaceWith(div);
        },
        { once: true }
      );
    });
  }

  function attachTagHandlers(root) {
    root.querySelectorAll(".article-ticker-tag").forEach((tag) => {
      tag.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        TTNChart.open(tag.dataset.tv, tag.dataset.label);
        document.getElementById("chart-panel")?.scrollIntoView({ behavior: "smooth" });
      });
    });
  }

  function attachOpenHandlers(root) {
    root.querySelectorAll(".open-article").forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        openModal(link.dataset.link);
      });
    });
  }

  function indexItems(items) {
    items.forEach((item) => {
      itemsIndex[item.link] = item;
    });
  }

  function renderFeatured(item) {
    const el = document.getElementById("featured-article");
    if (!item) {
      el.innerHTML = `<div class="featured-body"><p>No news available right now. Please check your internet connection.</p></div>`;
      return;
    }
    indexItems([item]);
    el.innerHTML = `
      ${thumbHtml(item, "lg")}
      <div class="featured-body">
        <div class="featured-meta"><span class="source">${escapeAttr(item.source)}</span> · ${timeAgo(item.pubDate)}</div>
        <h2><a href="#" class="open-article" data-link="${escapeAttr(item.link)}">${escapeAttr(item.title)}</a></h2>
        ${tickerTagsHtml(item)}
        <p style="margin-top:12px;"><a href="#" class="open-article" data-link="${escapeAttr(item.link)}" style="color:var(--accent);font-size:13px;">Read this story →</a></p>
      </div>`;
    attachTagHandlers(el);
    attachOpenHandlers(el);
    attachThumbFallbacks(el);
  }

  function renderFeed(items) {
    const el = document.getElementById("news-feed");
    if (!items.length) {
      el.innerHTML = `<p style="color:var(--text-dim);">News is temporarily unavailable.</p>`;
      return;
    }
    indexItems(items);
    el.innerHTML = items
      .map(
        (item) => `
      <article class="news-item">
        ${thumbHtml(item, "sm")}
        <div class="news-item-body">
          <div class="news-meta"><span class="source">${escapeAttr(item.source)}</span><span>${timeAgo(item.pubDate)}</span></div>
          <h3><a href="#" class="open-article" data-link="${escapeAttr(item.link)}">${escapeAttr(item.title)}</a></h3>
          ${tickerTagsHtml(item)}
        </div>
      </article>`
      )
      .join("");
    attachTagHandlers(el);
    attachOpenHandlers(el);
    attachThumbFallbacks(el);
  }

  let lastTrending = [];

  function renderTrending() {
    const counts = {};
    allItems.forEach((item) => {
      detectTickers(`${escapeAttr(item.title)} ${item.desc}`).forEach((t) => {
        counts[t.label] = (counts[t.label] || 0) + 1;
      });
    });
    const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 8);
    lastTrending = sorted;
    const el = document.getElementById("trending-list");
    if (!sorted.length) {
      el.innerHTML = `<li style="color:var(--text-faint);font-size:13px;">No data yet</li>`;
      return;
    }
    el.innerHTML = sorted
      .map(([label, count]) => {
        const entry = TTN_CONFIG.TICKER_DICTIONARY.find((d) => d.label === label);
        return `<li><a href="#" class="trending-tag" data-tv="${entry.tvSymbol}" data-label="${label}">${label} <span style="color:var(--text-faint);">· ${count} mention${count === 1 ? "" : "s"}</span></a></li>`;
      })
      .join("");
    el.querySelectorAll(".trending-tag").forEach((tag) => {
      tag.addEventListener("click", (e) => {
        e.preventDefault();
        TTNChart.open(tag.dataset.tv, tag.dataset.label);
      });
    });
  }

  function getTrending() {
    return lastTrending;
  }

  function getAllItems() {
    return allItems;
  }

  // Search the local editorial catalog immediately, even with no external feeds.
  const normalize = value => String(value || "").toLowerCase()
    .normalize("NFKD").replace(/\p{M}/gu, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();

  function searchRow(item, original) {
    const words = normalize([item.title, item.dek || item.desc, item.section || item.source,
      ...(item.tickers || [])].join(" "));
    const tokens = " " + words + " ";
    const aliases = TTN_CONFIG.TICKER_DICTIONARY.filter(entry =>
      entry.match.some(key => tokens.includes(" " + normalize(key) + " ")))
      .map(entry => normalize([entry.label, ...entry.match].join(" ")));
    return { item, original, words: (words + " " + aliases.join(" ")).split(" ") };
  }

  let catalog;
  let feedCache;
  let feedRows;
  function searchMatches(query) {
    if (!catalog && typeof TTN_ARTICLES !== "undefined") {
      catalog = TTN_ARTICLES.map(item => searchRow(item, true))
        .sort((a,b) => Date.parse(b.item.date) - Date.parse(a.item.date));
    }
    if (feedCache !== allItems) {
      feedRows = allItems.map(item => searchRow(item, false));
      feedCache = allItems;
    }
    const terms = [...new Set(normalize(query).split(" ").filter(Boolean))];
    if (!terms.length) return [];
    const matches = row => terms.every(term => row.words.some(word =>
      term.length <= 3 ? word === term : word.startsWith(term)));
    return [...(catalog || []).filter(matches), ...feedRows.filter(matches)];
  }

  function bindSearch(input) {
    // A standalone feed can have a filter without the homepage header.
    input.addEventListener("input", () => applySearch(input.value));
    const box = input.closest?.(".search-box");
    if (!box) return;
    const panel = document.createElement("div");
    panel.id = "search-results";
    panel.hidden = true;
    panel.setAttribute("role", "region");
    panel.setAttribute("aria-label", "Search results");
    input.setAttribute("aria-controls", panel.id);
    input.type = "search";
    input.setAttribute("autocomplete", "off");
    input.setAttribute("enterkeyhint", "search");
    const css = document.createElement("style");
    css.textContent = `
      #search-results{position:absolute;top:100%;right:12px;width:min(470px,calc(100vw - 24px));box-sizing:border-box;
        max-height:55vh;max-height:55dvh;overflow:auto;overscroll-behavior:contain;z-index:100;
        background:var(--surface);color:var(--text);border:1px solid var(--border);
        border-radius:10px;box-shadow:0 10px 30px #0002;text-align:left}
      #search-results a,#search-results div{display:block;padding:11px 15px;white-space:normal}
      #search-results a{color:var(--text);border-top:1px solid var(--border);font:600 15px/1.35 var(--font-body)}
      #search-results a:hover,#search-results a:focus{background:var(--surface-2);color:var(--accent)}
      #search-results small,#search-results div{display:block;color:var(--text-dim);font:500 12px/1.5 var(--font-body)}
    `;
    document.head.append(css);
    box.after(panel);

    function show() {
      if (!input.value.trim()) { panel.hidden = true; return; }
      const rows = searchMatches(input.value);
      const status = document.createElement("div");
      status.setAttribute("role", "status");
      status.textContent = rows.length ? rows.length + (rows.length === 1 ? " result" : " results") :
        "No results. Try another company, topic or ticker.";
      panel.replaceChildren(status);
      for (const { item, original } of rows) {
        const link = document.createElement("a");
        const label = document.createElement("small");
        if (original) {
          link.href = encodeURIComponent(item.id) + ".html";
          label.textContent = item.section + " · " + String(item.date || "").slice(0,10);
        } else {
          if (!/^https?:\/\//i.test(item.link)) continue;
          link.href = item.link;
          link.rel = "noopener";
          link.target = "_blank";
          label.textContent = item.source + " ↗";
        }
        link.append(label, item.title);
        panel.append(link);
      }
      panel.scrollTop = 0;
      panel.hidden = false;
    }
    input.addEventListener("input", show);
    input.addEventListener("focus", show);
    input.addEventListener("click", show);
    document.addEventListener("ttn-news-updated", () => {
      if (!panel.hidden && document.activeElement === input) { const offset = panel.scrollTop; show(); panel.scrollTop = offset; }
    });
    function dismiss(event) {
      if (!box.contains(event.target) && !panel.contains(event.target)) panel.hidden = true;
    }
    document.addEventListener("pointerdown", dismiss);
    document.addEventListener("focusin", dismiss);
    box.addEventListener("click", event => {
      if (event.target !== input) { input.focus(); show(); }
    });
    function keys(event) {
      if (event.isComposing) return;
      if (event.key === "Escape") {
        input.focus();
        panel.hidden = true;
      } else if (event.target === input && ["Enter", "ArrowDown"].includes(event.key)) {
        event.preventDefault();
        if (panel.hidden) show();
        if (!panel.hidden) panel.querySelector("a")?.focus();
      } else if (panel.contains(event.target) && ["ArrowDown","ArrowUp"].includes(event.key)) {
        event.preventDefault();
        const next = event.key === "ArrowDown" ? event.target.nextElementSibling : event.target.previousElementSibling;
        if (next?.tagName === "A") next.focus();
        else if (event.key === "ArrowUp") input.focus();
      }
    }
    input.addEventListener("keydown", keys);
    panel.addEventListener("keydown", keys);
  }

  function applySearch(query) {
    const filtered = query.trim() ? searchMatches(query).filter(row => !row.original).map(row => row.item) : allItems.slice(0, 12);
    renderFeed(filtered);
    if (query.trim() && !filtered.length) document.getElementById("news-feed").textContent = "No matching external news.";
  }

  function renderCurrent() {
    applySearch(document.getElementById("search-input")?.value || "");
    renderTrending();
    document.dispatchEvent(new Event("ttn-news-updated"));
  }

  function normalizeTitle(title) {
    return title
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s]/gu, "") // strip punctuation
      .replace(/\s+/g, " ")
      .trim();
  }

  // Law firms constantly push "investors should inquire about a class
  // action" press releases through the same wires as real financial news
  // whenever a stock drops. These aren't journalism, they're attorney
  // solicitation, and they clutter the feed. Filtered out by keyword match
  // rather than by source, since they get syndicated under normal outlet
  // bylines (Business Insider, PR Newswire, etc.) rather than a distinct
  // source name we could just exclude.
  const LEGAL_SOLICITATION_PATTERNS = [
    /class action/i,
    /investor rights/i,
    /securities fraud/i,
    /shareholder rights/i,
    /encourages .{0,40}investors to/i,
    /investors who (lost|suffered)/i,
    /(rosen|pomerantz|bragar eagel|kessler topaz|glancy prongay|levi ?& ?korsinsky|schall law|faruqi|kahn swick|johnson fistel|bronstein.{0,15}gewirtz|robbins geller|hagens berman) (law firm|llp|encourages|reminds|announces|files|is investigating)/i,
    /is investigating (claims|whether)/i,
    /law firm.{0,30}(investigation|investors)/i,
  ];
  function isLegalSolicitation(item) {
    const text = `${escapeAttr(item.title)} ${item.desc || ""}`;
    return LEGAL_SOLICITATION_PATTERNS.some((re) => re.test(text));
  }

  function dedupeItems(items) {
    const seenLinks = new Set();
    const seenTitles = new Set();
    const result = [];
    for (const item of items) {
      if (!item.link || !item.title) continue;
      const normTitle = normalizeTitle(item.title);
      if (seenLinks.has(item.link) || seenTitles.has(normTitle)) continue;
      seenLinks.add(item.link);
      seenTitles.add(normTitle);
      result.push(item);
    }
    return result;
  }

  // Groups items by source (each group already newest-first from the
  // earlier sort), then interleaves round-robin — one from each source in
  // turn — so a source that happens to publish a burst of items doesn't
  // flood the top of the feed and crowd out everyone else. Recency still
  // matters (each source's own queue is newest-first), it's just no longer
  // the *only* thing that decides order.
  function balanceBySource(items) {
    const bySource = new Map();
    items.forEach((item) => {
      const key = item.source;
      if (!bySource.has(key)) bySource.set(key, []);
      bySource.get(key).push(item);
    });
    const queues = [...bySource.values()];
    const result = [];
    let remaining = items.length;
    while (remaining > 0) {
      for (const queue of queues) {
        if (queue.length) {
          result.push(queue.shift());
          remaining--;
        }
      }
    }
    return result;
  }

  async function init() {
    const searchInput = document.getElementById("search-input");
    if (searchInput) bindSearch(searchInput);
    document.addEventListener("ttn-prices-updated", () => {
      if (allItems.length) renderCurrent();
    });
    // Publish each successful source as it arrives, without waiting for
    // slower feeds, market quotes or optional category photography.
    const combined = [];
    const accept = (items) => {
      if (!items.length) return;
      combined.push(...items);
      const sorted = combined.filter((i) => i.title && !isLegalSolicitation(i))
        .sort((a, b) => new Date(b.pubDate) - new Date(a.pubDate));
      allItems = balanceBySource(dedupeItems(sorted));
      renderCurrent();
    };
    await Promise.allSettled([
      fetchSnapshot("https://raw.githubusercontent.com/GlobTechCo/ttn-finans/main/data/news-feed.json").then(accept),
      fetchSnapshot("data/news-feed.json").then(accept),
      ...TTN_CONFIG.NEWS_FEEDS.filter(feed => feed.direct).map(feed => fetchDirectFeed(feed).then(accept)),
      fetchFinnhub().then(accept), fetchCurrents().then(accept), fetchApitube().then(accept),
    ]);
    if (!allItems.length) { renderCurrent(); return; }
    // Enrichment stays in the background. Headlines and source photos are
    // already usable even if either enrichment service fails.
    await Promise.allSettled([
      resolveTickerPrices(allItems.slice(0, 13)).then(renderCurrent),
      resolveCategoryPhotos(allItems.slice(0, 13).map(categoryFor)).then(renderCurrent),
    ]);
  }

  function openCustomModal(html) {
    const modal = ensureModal();
    document.getElementById("news-modal-body").innerHTML = html;
    attachTagHandlers(modal);
    attachThumbFallbacks(modal);
    showModal();
  }

  return {
    init,
    applySearch,
    openCustomModal,
    getTrending,
    getAllItems,
    resolveCategoryPhotos,
    getCategoryPhoto: (category, key) => pickCategoryPhoto(category, key || category),
    escapeAttr,
  };
})();
