/* Optional: paste a Cal.com / Calendly link here and every "Book" button goes straight to the calendar. */
const BOOKING_URL = '';
const EMAIL = 'hello@goldenda.com';
// Interface text in the page's language (<html lang="da"> or "en").
const DA = document.documentElement.lang === 'da';
const T = DA
  ? { open: 'Åbn menu', close: 'Luk menu', copy: 'Kopiér adresse', copied: 'Kopieret', copyMsg: 'Kopiér hele beskeden', copiedMsg: 'Kopieret. Indsæt den i en mail til os.', subject: 'Gennemgang af arbejdsgang: ', topic: t => 'Vi vil gerne høre om et ' + t + ' af vores proces: ', next: t => 'Næste eksempel: ' + t }
  : { open: 'Open menu', close: 'Close menu', copy: 'Copy address', copied: 'Copied', copyMsg: 'Copy the whole message', copiedMsg: 'Copied. Paste it into an email to us.', subject: 'Workflow review: ', topic: t => 'We would like to hear about a ' + t + ' of our process: ', next: t => 'Next example: ' + t };

document.documentElement.classList.add('js');
document.getElementById('yr').textContent = new Date().getFullYear();
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

if (BOOKING_URL) document.querySelectorAll('[data-book]').forEach(a => { a.href = BOOKING_URL; a.target = '_blank'; a.rel = 'noopener'; });

// Sticky nav border + active section
const nav = document.querySelector('header.nav');
const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 8);
window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
const links = [...document.querySelectorAll('.nav-links a')];
if ('IntersectionObserver' in window) {
  const spy = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) links.forEach(l => l.classList.toggle('active', !!e.target.id && l.getAttribute('href') === '#' + e.target.id));
  }), {rootMargin:'-45% 0px -50% 0px'});
  document.querySelectorAll('main section[id], main > section.hero').forEach(s => spy.observe(s));
}

// Mobile menu
const menuBtn = document.querySelector('.menu-btn'), mainNav = document.getElementById('main-nav');
const setMenu = open => { mainNav.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', open); menuBtn.setAttribute('aria-label', open ? T.close : T.open); };
menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
mainNav.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
const menuOpen = () => menuBtn.getAttribute('aria-expanded') === 'true';
document.addEventListener('keydown', e => { if (e.key === 'Escape' && menuOpen()) { setMenu(false); menuBtn.focus(); } });
document.addEventListener('click', e => { if (menuOpen() && !e.target.closest('.main-nav, .menu-btn')) setMenu(false); });
matchMedia('(min-width: 901px)').addEventListener('change', e => { if (e.matches) setMenu(false); });

// Hero mock: tabs that rotate on their own until the visitor interacts
(() => {
  const mock = document.getElementById('mock');
  const tabs = [...mock.querySelectorAll('[role=tab]')];
  const panels = tabs.map(t => document.getElementById(t.getAttribute('aria-controls')));
  const DUR = 8000; let i = 0, timer = null, nextTimer = null, stopped = reduce;
  // Agentic build: number the steps in each panel so CSS can play them in order.
  panels.forEach(p => { const steps = [...p.querySelectorAll('.doc-line, .oline, .req, .mock-foot')];
    steps.forEach((el, k) => { el.classList.add('b'); el.style.setProperty('--i', k); }); p.style.setProperty('--n', steps.length); });
  const build = p => { if (reduce) return; p.classList.remove('build'); void p.offsetWidth; p.classList.add('build'); };
  mock.style.setProperty('--dur', DUR + 'ms');
  if (stopped) mock.classList.remove('auto');
  const show = n => {
    i = (n + tabs.length) % tabs.length;
    tabs.forEach((t, k) => { const on = k === i; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; panels[k].hidden = !on;
      const p = t.querySelector('.prog'); p.style.animation = 'none'; void p.offsetWidth; p.style.animation = ''; });
    const p = panels[i], btn = p.querySelector('.approve:not(.next-ex)'), nx = p.querySelector('.next-ex'), f = p.querySelector('.mock-foot > span');
    clearTimeout(nextTimer);
    if (btn && btn.classList.contains('done')) { btn.classList.remove('done'); btn.textContent = btn.dataset.orig; btn.removeAttribute('aria-pressed'); btn.hidden = false; f.innerHTML = f.dataset.orig; f.removeAttribute('role'); }
    if (nx) nx.hidden = true;
    build(p);
  };
  const schedule = () => { clearTimeout(timer); if (!stopped && !mock.classList.contains('paused')) timer = setTimeout(() => { show(i + 1); schedule(); }, DUR); };
  const stop = () => { stopped = true; clearTimeout(timer); mock.classList.remove('auto'); };
  tabs.forEach((t, k) => t.addEventListener('click', () => { stop(); show(k); }));
  // Approve buttons work: the visitor plays the person who approves. The rotation stops so they can read the
  // result; a moment later the button offers the next example, so the demo never ends in a dead end.
  const label = t => t.firstChild.textContent.trim();
  panels.forEach((p, k) => { const f = p.querySelector('.mock-foot > span'); f.dataset.orig = f.innerHTML;
    const nx = document.createElement('button'); nx.type = 'button'; nx.className = 'approve next-ex'; nx.hidden = true;
    nx.textContent = T.next(label(tabs[(k + 1) % tabs.length])); nx.addEventListener('click', () => { show(k + 1); tabs[i].focus({preventScroll: true}); });
    p.querySelector('.mock-foot').appendChild(nx); });
  mock.querySelectorAll('.approve:not(.next-ex)').forEach(btn => { btn.dataset.orig = btn.textContent; btn.addEventListener('click', () => {
    if (btn.classList.contains('done')) return;
    stop(); const p = btn.closest('.panel'); p.classList.remove('build');
    btn.classList.add('done'); btn.textContent = btn.dataset.done; btn.setAttribute('aria-pressed', 'true');
    const f = p.querySelector('.mock-foot > span'); f.innerHTML = btn.dataset.note; f.setAttribute('role', 'status');
    const hadFocus = document.activeElement === btn, nx = p.querySelector('.next-ex');
    clearTimeout(nextTimer);
    nextTimer = setTimeout(() => { if (p.hidden) return; btn.hidden = true; nx.hidden = false; if (hadFocus) nx.focus({preventScroll: true}); }, reduce ? 0 : 1400);
  }); });
  mock.querySelector('[role=tablist]').addEventListener('keydown', e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (d) { e.preventDefault(); stop(); show(i + d); tabs[i].focus(); }
  });
  // Pausing restarts the current step's timer on resume; the progress bar resumes from where it was.
  mock.addEventListener('pointerenter', e => { if (e.pointerType !== 'mouse') return; mock.classList.add('paused'); clearTimeout(timer); });
  mock.addEventListener('pointerleave', e => { if (e.pointerType !== 'mouse') return; mock.classList.remove('paused'); schedule(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden) clearTimeout(timer); else schedule(); });
  let onScreen = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => {
    if (e.isIntersecting === onScreen) return; onScreen = e.isIntersecting;
    if (onScreen) { mock.classList.remove('paused'); show(i); schedule(); } else { mock.classList.add('paused'); clearTimeout(timer); }
  }, {threshold: 0.2}).observe(mock);
  show(0); schedule();
})();

// Contact: copy address, and a form that composes an email
document.getElementById('copyEmail').addEventListener('click', e => {
  const b = e.currentTarget;
  const done = () => { b.textContent = T.copied; setTimeout(() => b.textContent = T.copy, 1600); };
  const show = () => { b.textContent = EMAIL; setTimeout(() => b.textContent = T.copy, 4000); };
  try { navigator.clipboard.writeText(EMAIL).then(done, show); } catch (_) { show(); }
});
document.querySelectorAll('[data-topic], [data-prefill]').forEach(a => a.addEventListener('click', e => {
  const m = document.getElementById('f-msg');
  if (!m.value.trim()) m.value = a.dataset.prefill || T.topic(a.dataset.topic);
  clearErr(m);
  e.preventDefault();
  history.replaceState(null, '', '#contact');
  document.getElementById('contactForm').scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'center'});
  m.focus({preventScroll: true}); m.setSelectionRange(m.value.length, m.value.length);
}));
function clearErr(el) { el.removeAttribute('aria-invalid'); const m = document.getElementById(el.getAttribute('aria-describedby')); if (m) m.hidden = true; }
['f-name','f-company','f-msg'].forEach(id => { const el = document.getElementById(id); el.addEventListener('input', () => { if (el.value.trim()) clearErr(el); }); });
document.getElementById('contactForm').addEventListener('submit', e => {
  e.preventDefault();
  const f = e.currentTarget, v = k => f.elements[k].value.trim();
  const missing = ['name','company','msg'].filter(k => !v(k));
  ['name','company','msg'].forEach(k => { const el = f.elements[k], bad = missing.includes(k);
    if (bad) { el.setAttribute('aria-invalid', 'true'); document.getElementById(el.getAttribute('aria-describedby')).hidden = false; } else clearErr(el); });
  if (missing.length) { f.elements[missing[0]].focus(); return; }
  const subject = T.subject + v('company');
  const body = v('msg') + '\n\n' + v('name') + '\n' + v('company');
  location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
  // Many people use webmail, where mailto links open nothing: always say what to do next,
  // and give them the whole message on the clipboard so they can paste it into Outlook/Gmail.
  const sent = document.getElementById('formSent');
  sent.hidden = false;
  let cb = document.getElementById('copyMsg');
  if (!cb) {
    cb = document.createElement('button');
    cb.type = 'button'; cb.id = 'copyMsg'; cb.className = 'copy copy-msg';
    sent.after(cb);
  }
  cb.textContent = T.copyMsg;
  cb.onclick = () => {
    const text = 'To: ' + EMAIL + '\n' + (DA ? 'Emne: ' : 'Subject: ') + subject + '\n\n' + body;
    const ok = () => { cb.textContent = T.copiedMsg; setTimeout(() => cb.textContent = T.copyMsg, 2200); };
    try { navigator.clipboard.writeText(text).then(ok, () => { f.elements.msg.select(); }); } catch (_) { f.elements.msg.select(); }
  };
});

// Danish-speaking visitors who land on the English page get a one-line offer to switch.
// Nothing is stored: no cookies, no localStorage.
if (!DA) {
  const langs = (navigator.languages || [navigator.language || '']).map(l => String(l).toLowerCase());
  const daLink = document.querySelector('a.lang[hreflang="da"]');
  if (daLink && langs.some(l => l === 'da' || l.startsWith('da-'))) {
    const bar = document.createElement('div');
    bar.className = 'lang-hint'; bar.setAttribute('lang', 'da'); bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Dansk version');
    bar.innerHTML = '<div class="wrap lang-hint-in"><span>Siden findes også på dansk.</span><a href="' + daLink.getAttribute('href') + '">Skift til dansk →</a><button type="button" aria-label="Luk">×</button></div>';
    bar.querySelector('button').addEventListener('click', () => bar.remove());
    document.querySelector('header.nav').before(bar);
  }
}

// Gentle reveal: content is visible by default; only elements below the fold fade in.
if ('IntersectionObserver' in window && !reduce) {
  const els = [...document.querySelectorAll('.reveal, .bars')].filter(el => el.getBoundingClientRect().top > innerHeight);
  els.forEach(el => el.classList.add('pending'));
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (en.isIntersecting) { en.target.classList.remove('pending'); io.unobserve(en.target); }
  }), {rootMargin:'0px 0px -8% 0px'});
  els.forEach(el => io.observe(el));
}
