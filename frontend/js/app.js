const API = 'https://cargo-intelligence.onrender.com';
const $ = id => document.getElementById(id);
const esc = v => String(v ?? '—').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const level = v => String(v ?? '').toLowerCase().split(' ')[0];
const badge = v => `<span class="badge ${esc(level(v))}">${esc(v)}</span>`;
const saved = v => v === true ? 'Yes' : v === false ? 'No' : 'Not reported';

const store = {
  get(key) { try { return JSON.parse(sessionStorage.getItem(key)) || []; } catch { return []; } },
  add(key, item) {
    try { sessionStorage.setItem(key, JSON.stringify([{ ...item, at: new Date().toLocaleString() }, ...this.get(key)].slice(0, 100))); } catch {}
  }
};

async function request(path, options) {
  let res;
  try { res = await fetch(API + path, { ...options, signal: AbortSignal.timeout(60000) }); }
  catch (e) {
    throw new Error(e.name === 'TimeoutError' ? 'The request timed out. Try again.' : `Cannot reach ${API}. Check that FastAPI is running and CORS allows this page.`);
  }
  const data = await res.json().catch(() => null);
  if (!res.ok || !data || data.error || data.success === false) {
    const d = data?.detail ?? data?.error ?? data?.message;
    const msg = Array.isArray(d) ? d.map(x => `${x.loc?.at(-1)}: ${x.msg}`).join('; ') : d;
    throw new Error(msg || `Request failed (HTTP ${res.status}).`);
  }
  return data;
}
const showError = (el, e) => el.innerHTML = `<div class="error" role="alert">${esc(e.message)}</div>`;

function route() {
  const id = $(location.hash.slice(1)) ? location.hash.slice(1) : 'dashboard';
  document.querySelectorAll('main section').forEach(s => s.classList.toggle('show', s.id === id));
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('active', a.hash === '#' + id));
  if (id === 'dashboard') renderDashboard();
  if (id === 'history') renderHistory();
}
window.addEventListener('hashchange', route);
window.addEventListener('DOMContentLoaded', () => {
  $('apiUrl').textContent = API;
  $('collapse').onclick = () => $('side').classList.toggle('collapsed');
  $('clear').onclick = () => { sessionStorage.clear(); $('clear').textContent = 'Session results cleared'; };
  route();
});
