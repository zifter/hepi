/* The page is complete without this file. It shows the chosen language, keeps it in the links, and copies commands. */
"use strict";
(() => {
  const root = document.documentElement;
  const show = lang => {
    root.lang = lang;
    document.title = root.dataset[lang];
    document.querySelectorAll('a[href$=".html"],a[href*=".html?"],a[href*=".html#"]').forEach(a => {
      if (/^https?:/.test(a.getAttribute('href'))) return;
      const [path, hash] = a.getAttribute('href').split('#');
      a.setAttribute('href', path.split('?')[0] + (lang === 'ru' ? '?lang=ru' : '') + (hash ? '#' + hash : ''));
    });
    document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
  };
  const first = new URLSearchParams(location.search).get('lang') === 'ru' ? 'ru' : 'en';
  root.lang = first;  // before the page is drawn
  document.addEventListener('DOMContentLoaded', () => {
    show(first);
    document.addEventListener('click', e => {
      const l = e.target.closest('[data-lang]'), c = e.target.closest('[data-copy]');
      if (l) {
        show(l.dataset.lang);
        const u = new URL(location);
        l.dataset.lang === 'ru' ? u.searchParams.set('lang', 'ru') : u.searchParams.delete('lang');
        try { history.replaceState(null, '', u); } catch (err) { /* a page opened from a file */ }
      }
      if (c && navigator.clipboard) navigator.clipboard.writeText(c.dataset.copy).then(() => { c.classList.add('done'); setTimeout(() => c.classList.remove('done'), 1200); });
    });
  });
})();
