/* The page is complete without this file. It shows the chosen language, keeps it in the links, switches the theme, and copies commands. */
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
    name();
  };
  const first = new URLSearchParams(location.search).get('lang') === 'ru' ? 'ru' : 'en';
  root.lang = first;  // before the page is drawn
  const KEY = 'hepi-theme';  // the same key as on the home page
  try { const v = localStorage.getItem(KEY); if (v === 'light' || v === 'dark') root.dataset.theme = v; } catch (err) { /* no storage */ }
  const dark = () => root.dataset.theme === 'dark';
  const button = document.createElement('button');
  const name = () => {
    button.title = root.lang === 'ru' ? (dark() ? 'Включить светлую тему' : 'Включить тёмную тему') : `Switch to the ${dark() ? 'light' : 'dark'} theme`;
    button.setAttribute('aria-label', button.title);
  };
  button.type = 'button';
  button.className = 'theme';
  button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6 7 7M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Z"/></svg>';
  button.onclick = () => {
    root.dataset.theme = dark() ? 'light' : 'dark';
    try { localStorage.setItem(KEY, root.dataset.theme); } catch (err) { /* no storage */ }
    name();
  };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelector('header .seg')?.before(button);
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
