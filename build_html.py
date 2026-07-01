import json, os, base64

ROOT = os.path.dirname(os.path.abspath(__file__))
catalog = json.load(open(os.path.join(ROOT, 'catalog.json'), encoding='utf-8'))
GIT_REPO_URL = 'https://github.com/Nookweb-SDE/-ecc-catalog-explorer'

hero_path = os.path.join(ROOT, 'assets', 'hero.png')
hero_b64 = base64.b64encode(open(hero_path, 'rb').read()).decode('ascii') if os.path.isfile(hero_path) else ''

n_skill = sum(1 for x in catalog if x['category'] == 'skill')
n_agent = sum(1 for x in catalog if x['category'] == 'agent')
n_command = sum(1 for x in catalog if x['category'] == 'command')
n_daily = sum(1 for x in catalog if x.get('daily'))

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>ECC Catalog Explorer — __TOTAL__ skills/agents/commands</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root {
    --bg: #0d1117;
    --panel: #161b22;
    --border: #30363d;
    --text: #e6edf3;
    --muted: #8b949e;
    --accent: #58a6ff;
    --skill: #3fb950;
    --agent: #d29922;
    --command: #f778ba;
    --star: #f0b429;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    height: 100vh;
    overflow: hidden;
  }
  #sidebar {
    width: 400px;
    min-width: 280px;
    max-width: 80vw;
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    background: var(--panel);
    flex-shrink: 0;
  }
  #resizer {
    width: 6px;
    flex-shrink: 0;
    cursor: col-resize;
    background: transparent;
  }
  #resizer:hover, #resizer.dragging { background: var(--accent); }
  #back-btn {
    display: none;
    background: var(--panel);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    cursor: pointer;
    margin-bottom: 16px;
  }
  #tooltip {
    position: fixed;
    z-index: 2000;
    background: #010409;
    border: 1px solid var(--accent);
    color: var(--text);
    padding: 9px 13px;
    border-radius: 7px;
    font-size: 12.5px;
    line-height: 1.55;
    max-width: 320px;
    pointer-events: none;
    opacity: 0;
    box-shadow: 0 10px 28px rgba(0,0,0,0.55);
    transition: opacity 0.08s;
  }
  #tooltip.show { opacity: 1; }
  .has-tip { cursor: help; }
  @media (max-width: 760px) {
    body { overflow: visible; height: auto; }
    #resizer { display: none; }
    #sidebar { width: 100% !important; max-width: 100%; min-width: 0; height: 100vh; }
    #detail { max-width: 100%; padding: 20px 16px; }
    body.item-open #sidebar { display: none; }
    body:not(.item-open) #detail { display: none; }
    #back-btn { display: inline-block; }
    #tooltip { max-width: 85vw; }
  }
  #hero {
    width: 100%;
    display: block;
    border-bottom: 1px solid var(--border);
    cursor: zoom-in;
    transition: opacity 0.15s;
  }
  #hero:hover { opacity: 0.85; }
  #lightbox {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(1,4,9,0.92);
    z-index: 1000;
    align-items: center;
    justify-content: center;
    cursor: zoom-out;
    padding: 40px;
  }
  #lightbox.open { display: flex; }
  #lightbox img {
    max-width: 95vw;
    max-height: 92vh;
    border-radius: 10px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.6);
  }
  #lightbox-close {
    position: fixed;
    top: 20px;
    right: 28px;
    font-size: 28px;
    color: var(--text);
    cursor: pointer;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 50%;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
  }
  #header {
    padding: 14px 16px 10px;
    border-bottom: 1px solid var(--border);
  }
  #header h1 { font-size: 15px; margin: 0 0 8px; }
  #header .sub { color: var(--muted); font-size: 12px; margin-bottom: 10px; }
  #search {
    width: 100%;
    padding: 8px 10px;
    background: #010409;
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text);
    font-size: 13px;
  }
  #controls-row { display: flex; align-items: center; justify-content: space-between; margin-top: 10px; }
  #tabs { display: flex; gap: 6px; flex-wrap: wrap; }
  .tab {
    padding: 5px 10px;
    border-radius: 14px;
    font-size: 12px;
    cursor: pointer;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--muted);
    white-space: nowrap;
  }
  .tab.active { background: var(--accent); color: #0d1117; border-color: var(--accent); font-weight: 600; }
  .tab.daily.active { background: var(--star); border-color: var(--star); }
  #lang-toggle {
    display: flex;
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
    font-size: 11px;
    flex-shrink: 0;
    margin-left: 8px;
  }
  #lang-toggle button {
    border: none;
    background: transparent;
    color: var(--muted);
    padding: 5px 9px;
    cursor: pointer;
    font-size: 11px;
  }
  #lang-toggle button.active { background: var(--accent); color: #0d1117; font-weight: 700; }
  #git-link {
    margin: 12px 0 0;
    font-size: 15px;
  }
  #git-link a {
    color: var(--accent);
    text-decoration: none;
  }
  #git-link a:hover { text-decoration: underline; }
  #count { font-size: 11px; color: var(--muted); padding: 8px 16px 4px; }
  #list { flex: 1; overflow-y: auto; padding: 4px 8px 16px; }
  .item {
    padding: 9px 10px;
    border-radius: 6px;
    cursor: pointer;
    margin-bottom: 2px;
  }
  .item:hover { background: #1c2128; }
  .item.selected { background: #1c2b3a; border: 1px solid var(--accent); }
  .item .id { font-size: 13px; font-weight: 600; }
  .item .star { color: var(--star); margin-right: 3px; }
  .item .desc {
    font-size: 11.5px;
    color: var(--muted);
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    margin-top: 2px;
  }
  .badge {
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    padding: 1px 6px;
    border-radius: 4px;
    margin-right: 6px;
    vertical-align: middle;
  }
  .badge.skill { background: rgba(63,185,80,0.15); color: var(--skill); }
  .badge.agent { background: rgba(210,153,34,0.15); color: var(--agent); }
  .badge.command { background: rgba(247,120,186,0.15); color: var(--command); }
  #detail {
    flex: 1;
    overflow-y: auto;
    padding: 32px 48px;
    max-width: 900px;
  }
  #detail h2 { margin-top: 0; font-size: 26px; }
  #detail .meta-row { color: var(--muted); font-size: 13px; margin-bottom: 18px; }
  #detail .lead {
    font-size: 15px;
    color: #c9d1d9;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 16px;
  }
  #detail .daily-box {
    font-size: 14px;
    color: #ffe9b3;
    background: rgba(240,180,41,0.1);
    border: 1px solid rgba(240,180,41,0.4);
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 24px;
  }
  #detail .daily-box b { color: var(--star); }
  #detail .lang-note {
    font-size: 11.5px;
    color: var(--muted);
    margin-bottom: 24px;
    font-style: italic;
  }
  #detail .prose h1, #detail .prose h2, #detail .prose h3 { color: var(--text); margin-top: 28px; }
  #detail .prose p { line-height: 1.6; color: #c9d1d9; }
  #detail .prose code {
    background: #010409;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 12.5px;
    color: #79c0ff;
  }
  #detail .prose pre {
    background: #010409;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px 14px;
    overflow-x: auto;
  }
  #detail .prose pre code { background: none; padding: 0; color: #c9d1d9; }
  #detail .prose ul, #detail .prose ol { line-height: 1.6; color: #c9d1d9; }
  #detail .prose blockquote {
    border-left: 3px solid var(--accent);
    margin: 0;
    padding: 4px 14px;
    color: var(--muted);
  }
  #empty { color: var(--muted); padding: 48px; font-size: 14px; }
  ::-webkit-scrollbar { width: 10px; }
  ::-webkit-scrollbar-thumb { background: #30363d; border-radius: 5px; }
</style>
</head>
<body>

<div id="lightbox">
  <div id="lightbox-close">&times;</div>
  <img id="lightbox-img" src="" alt="ECC ampliado">
</div>

<div id="sidebar">
  __HERO__
  <div id="header">
    <h1>ECC Catalog Explorer</h1>
    <div class="sub">affaan-m/ECC — __N_SKILL__ skills · __N_AGENT__ agents · __N_COMMAND__ commands</div>
    <input id="search" placeholder="Buscar por nome ou descrição..." autocomplete="off">
    <div id="controls-row">
      <div id="tabs">
        <div class="tab active" data-cat="all">Todos</div>
        <div class="tab daily has-tip" data-cat="daily" data-tip="daily">⭐ Dia a dia</div>
        <div class="tab" data-cat="skill">🧩 Skills</div>
        <div class="tab" data-cat="agent">🤖 Agents</div>
        <div class="tab" data-cat="command">⚡ Commands</div>
      </div>
      <div id="lang-toggle">
        <button data-lang="pt" class="active">PT-BR</button>
        <button data-lang="en">EN</button>
      </div>
    </div>
    <h2 id="git-link"><a href="__GIT_REPO_URL__" target="_blank" rel="noopener">📦 Ver / clonar no GitHub</a></h2>
  </div>
  <div id="count"></div>
  <div id="list"></div>
</div>
<div id="resizer"></div>
<div id="detail"><div id="empty">Selecione um item na lista à esquerda para ver a descrição completa.</div></div>
<div id="tooltip"></div>

<script id="catalog-data" type="application/json">__CATALOG_JSON__</script>
<script>
const catalog = JSON.parse(document.getElementById('catalog-data').textContent);
let activeCat = 'all';
let query = '';
let selectedIdx = null;
let lang = 'pt';

function desc(item) {
  return lang === 'pt' ? (item.description_pt || item.description) : item.description;
}

function body(item) {
  return lang === 'pt' ? (item.body_pt || item.body) : item.body;
}

function mdToHtml(md) {
  if (!md) return '';
  let html = md.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  html = html.replace(/```([a-zA-Z0-9]*)\n([\s\S]*?)```/g, (m, lang, code) => `<pre><code>${code}</code></pre>`);
  html = html.replace(/^#### (.*)$/gm, '<h4>$1</h4>');
  html = html.replace(/^### (.*)$/gm, '<h3>$1</h3>');
  html = html.replace(/^## (.*)$/gm, '<h2>$1</h2>');
  html = html.replace(/^# (.*)$/gm, '<h1>$1</h1>');
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/`([^`]+?)`/g, '<code>$1</code>');
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  html = html.replace(/^&gt; (.*)$/gm, '<blockquote>$1</blockquote>');
  html = html.replace(/(^|\n)((?:- .*(?:\n|$))+)/g, (m, pre, block) => {
    const items = block.trim().split('\n').map(l => `<li>${l.replace(/^- /, '')}</li>`).join('');
    return `${pre}<ul>${items}</ul>`;
  });
  html = html.replace(/(^|\n)((?:\d+\. .*(?:\n|$))+)/g, (m, pre, block) => {
    const items = block.trim().split('\n').map(l => `<li>${l.replace(/^\d+\. /, '')}</li>`).join('');
    return `${pre}<ol>${items}</ol>`;
  });
  html = html.replace(/^---$/gm, '<hr>');
  html = html.split('\n\n').map(block => {
    const t = block.trim();
    if (!t) return '';
    if (/^<(h\d|ul|ol|pre|blockquote|hr)/.test(t)) return t;
    return `<p>${t.replace(/\n/g, '<br>')}</p>`;
  }).join('\n');
  return html;
}

const CAT_ICON = { skill: '🧩', agent: '🤖', command: '⚡' };
const CAT_EXPLAIN = {
  skill: '<b>🧩 Skill</b> — um "manual de instruções" que o Claude consulta quando precisa fazer uma tarefa específica melhor (ex: revisar segurança, escrever teste). Não roda sozinho: é ativado conforme o pedido combina com o que ele ensina.',
  agent: '<b>🤖 Agent</b> — um "assistente especializado" dentro do Claude Code, com um papel focado (ex: revisor de código, arquiteto). Você aciona um agent pra uma tarefa específica e ele trabalha com mais autonomia que uma skill.',
  command: '<b>⚡ Command</b> — um atalho de texto (ex: <code>/code-review</code>) que dispara uma automação ou fluxo de trabalho pronto, sem precisar explicar tudo de novo toda vez.',
  daily: '<b>⭐ Dia a dia</b> — 30 itens escolhidos à mão (dos 436) por serem os que mais valem a pena no uso diário. Cada um tem uma explicação de por que ele ajuda.',
};

const tooltipEl = document.getElementById('tooltip');
function showTooltip(evt, html) {
  tooltipEl.innerHTML = html;
  tooltipEl.classList.add('show');
  const x = Math.min(evt.clientX + 16, window.innerWidth - tooltipEl.offsetWidth - 16);
  const y = Math.min(evt.clientY + 16, window.innerHeight - tooltipEl.offsetHeight - 16);
  tooltipEl.style.left = Math.max(8, x) + 'px';
  tooltipEl.style.top = Math.max(8, y) + 'px';
}
function moveTooltip(evt) {
  if (!tooltipEl.classList.contains('show')) return;
  const x = Math.min(evt.clientX + 16, window.innerWidth - tooltipEl.offsetWidth - 16);
  const y = Math.min(evt.clientY + 16, window.innerHeight - tooltipEl.offsetHeight - 16);
  tooltipEl.style.left = Math.max(8, x) + 'px';
  tooltipEl.style.top = Math.max(8, y) + 'px';
}
function hideTooltip() {
  tooltipEl.classList.remove('show');
}
function wireTooltip(el, html) {
  if (!el) return;
  el.classList.add('has-tip');
  el.addEventListener('mouseenter', (e) => showTooltip(e, html));
  el.addEventListener('mousemove', moveTooltip);
  el.addEventListener('mouseleave', hideTooltip);
}

function render() {
  const list = document.getElementById('list');
  const filtered = catalog.filter(item => {
    if (activeCat === 'daily' && !item.daily) return false;
    if (activeCat !== 'all' && activeCat !== 'daily' && item.category !== activeCat) return false;
    if (!query) return true;
    const q = query.toLowerCase();
    return item.id.toLowerCase().includes(q) || desc(item).toLowerCase().includes(q) || item.description.toLowerCase().includes(q);
  });
  document.getElementById('count').textContent = `${filtered.length} de ${catalog.length} itens`;
  list.innerHTML = '';
  filtered.forEach((item) => {
    const realIdx = catalog.indexOf(item);
    const div = document.createElement('div');
    div.className = 'item' + (realIdx === selectedIdx ? ' selected' : '');
    div.innerHTML = `${item.daily ? '<span class="star">⭐</span>' : ''}<span class="badge ${item.category}">${CAT_ICON[item.category]} ${item.category}</span><span class="id">${item.id}</span>
      <div class="desc">${desc(item)}</div>`;
    div.onclick = () => {
      selectedIdx = realIdx;
      renderDetail();
      render();
      document.body.classList.add('item-open');
    };
    wireTooltip(div.querySelector('.badge'), CAT_EXPLAIN[item.category]);
    wireTooltip(div.querySelector('.desc'), desc(item));
    list.appendChild(div);
  });
}

function renderDetail() {
  const el = document.getElementById('detail');
  if (selectedIdx === null) {
    el.innerHTML = '<div id="empty">Selecione um item na lista à esquerda para ver a descrição completa.</div>';
    return;
  }
  const item = catalog[selectedIdx];
  let metaBits = [`<span class="badge ${item.category}">${CAT_ICON[item.category]} ${item.category}</span>`];
  if (item.model) metaBits.push(`modelo: <strong>${item.model}</strong>`);
  if (item.tools) metaBits.push(`tools: <strong>${item.tools}</strong>`);
  if (item.argumentHint) metaBits.push(`args: <strong>${item.argumentHint}</strong>`);
  const dailyBox = item.daily
    ? `<div class="daily-box"><b>⭐ Uso no dia a dia:</b> ${item.dailyReason}</div>`
    : '';
  el.innerHTML = `
    <button id="back-btn">← Voltar pra lista</button>
    <h2>${item.daily ? '⭐ ' : ''}${item.id}</h2>
    <div class="meta-row">${metaBits.join(' &nbsp;·&nbsp; ')}</div>
    <div class="lead">${desc(item)}</div>
    ${dailyBox}
    <div class="lang-note">Tradução automática (PT-BR) preservando blocos de código, comandos e nomes técnicos no original. Troque pra EN no topo pra ver o texto-fonte em inglês.</div>
    <div class="prose">${mdToHtml(body(item))}</div>
  `;
  el.querySelector('#back-btn').onclick = () => document.body.classList.remove('item-open');
  wireTooltip(el.querySelector('.badge'), CAT_EXPLAIN[item.category]);
  el.scrollTop = 0;
}

document.getElementById('search').addEventListener('input', (e) => {
  query = e.target.value;
  render();
});

document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    activeCat = tab.dataset.cat;
    render();
  });
  const tipKey = tab.dataset.tip || tab.dataset.cat;
  if (CAT_EXPLAIN[tipKey]) wireTooltip(tab, CAT_EXPLAIN[tipKey]);
});

const resizer = document.getElementById('resizer');
const sidebarEl = document.getElementById('sidebar');
let isResizing = false;
resizer.addEventListener('mousedown', () => {
  isResizing = true;
  resizer.classList.add('dragging');
  document.body.style.userSelect = 'none';
});
document.addEventListener('mousemove', (e) => {
  if (!isResizing) return;
  const w = Math.min(Math.max(e.clientX, 280), Math.round(window.innerWidth * 0.8));
  sidebarEl.style.width = w + 'px';
});
document.addEventListener('mouseup', () => {
  if (!isResizing) return;
  isResizing = false;
  resizer.classList.remove('dragging');
  document.body.style.userSelect = '';
});

document.querySelectorAll('#lang-toggle button').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#lang-toggle button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    lang = btn.dataset.lang;
    render();
    renderDetail();
  });
});

const heroEl = document.getElementById('hero');
if (heroEl) {
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightbox-img');
  heroEl.addEventListener('click', () => {
    lightboxImg.src = heroEl.src;
    lightbox.classList.add('open');
  });
  const closeLightbox = () => lightbox.classList.remove('open');
  lightbox.addEventListener('click', closeLightbox);
  document.getElementById('lightbox-close').addEventListener('click', closeLightbox);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeLightbox();
  });
}

render();
</script>
</body>
</html>
"""

hero_html = f'<img id="hero" src="data:image/png;base64,{hero_b64}" alt="ECC">' if hero_b64 else ''

catalog_json = json.dumps(catalog, ensure_ascii=False).replace('</script>', '<\\/script>')
out = HTML_TEMPLATE
out = out.replace('__CATALOG_JSON__', catalog_json)
out = out.replace('__HERO__', hero_html)
out = out.replace('__TOTAL__', str(len(catalog)))
out = out.replace('__N_SKILL__', str(n_skill))
out = out.replace('__N_AGENT__', str(n_agent))
out = out.replace('__N_COMMAND__', str(n_command))
out = out.replace('__GIT_REPO_URL__', GIT_REPO_URL)

out_path = os.path.join(ROOT, 'catalog.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(out)
print('Wrote', out_path, len(out), 'bytes', '| daily picks:', n_daily)
