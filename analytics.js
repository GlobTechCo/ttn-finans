/* TTN GA4: measurement ID confirmed by the site owner on 2026-10-26.
   One configuration per page, activated only by analytics consent. */
(() => {
  const id = 'G-2VM6S0QL1H';
  const optOut = 'ttn_finance_ga4_disabled';
  function excluded() {
    try { return localStorage.getItem(optOut) === '1'; } catch (_) { return false; }
  }
  let initialized = false;
  function apply(choice) {
    if (excluded()) choice = 'denied';
    window['ga-disable-' + id] = choice !== 'accepted';
    if (choice !== 'accepted') {
      if (initialized) window.gtag('consent', 'update', {analytics_storage:'denied'});
      return;
    }
    if (initialized) {window.gtag('consent','update',{analytics_storage:'granted'});return;}
    initialized = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () {window.dataLayer.push(arguments);};
    window.gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    window.gtag('js', new Date());
    window.gtag('config',id,{allow_google_signals:false,allow_ad_personalization_signals:false});
    const script = document.createElement('script');
    script.async = true;script.id = 'ttn-google-analytics';
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.appendChild(script);
  }
  window.addEventListener('ttn:consent',event => apply(event.detail));
  let choice;try {choice = localStorage.getItem('ttn_cookie_consent');} catch (_) {}
  apply(choice);
  window.addEventListener('storage', e => {
    if (e.key === optOut && e.newValue === '1') apply('denied');
  });

  const allowed = () => initialized && !window['ga-disable-' + id] && !excluded();
  function emit(name, params = {}) {
    if (allowed()) window.gtag('event', name, {send_to: id, ...params});
  }
  function measure() {
    const body = document.querySelector('.article-body') || document.querySelector('.editorial-body');
    if (body) {
      function depth() {
        if (!allowed() || document.hidden) return;
        const box = body.getBoundingClientRect();
        if (box.height > 0 && box.bottom > 0 && box.top + box.height * 0.9 <= innerHeight) {
          window.removeEventListener('scroll', depth);
          emit('article_read_90');
        }
      }
      window.addEventListener('scroll', depth, {passive:true});
      document.addEventListener('click', e => {
        const link = e.target.closest('.editorial-related a[href], .related-reading a[href]');
        if (!e.defaultPrevented && link && link.origin === location.origin && link.pathname !== location.pathname)
          emit('related_article_click');
      });
    }

    // Only count a valid result following a user edit. Never send amounts or form values.
    for (const prefix of ['loan','ci','pnl','fx','crypto','rt']) {
      const output = document.getElementById(prefix === 'rt' ? 'rt-balance' : prefix + '-result');
      if (!output) continue;
      let pending = false, timer;
      function edited(e) {
        if (!e.isTrusted || !e.target.id?.startsWith(prefix + '-')) return;
        clearTimeout(timer);
        pending = allowed();
      }
      document.addEventListener('input', edited, true);
      document.addEventListener('click', e => {
        if (e.target.closest('#' + prefix + '-swap')) edited(e);
      }, true);
      new MutationObserver(() => {
        if (!pending) return;
        clearTimeout(timer);
        timer = setTimeout(() => {
          pending = false;
          if (/\d/.test(output.textContent) && !output.closest('[hidden]'))
            emit('calculator_result', {calculator_type:prefix});
        }, 900);
      }).observe(output, {childList:true, characterData:true, subtree:true});
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', measure);
  else measure();

})();
