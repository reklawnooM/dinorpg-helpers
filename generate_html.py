import json
from pathlib import Path

HERE = Path(__file__).parent

with open(HERE / "skill_data.json", encoding="utf-8") as f:
    data = json.load(f)

json_str = json.dumps(data, ensure_ascii=False, separators=(',', ':'))

PART1 = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Arbre des Compétences</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap">
<style>
/* ── Light tokens ─────────────────────────────────────────── */
:root {
  --bg:      #f8fafc;
  --bg2:     #ffffff;
  --bg3:     #f1f5f9;
  --border:  #e2e8f0;
  --text:    #0f172a;
  --muted:   #64748b;
  --dim:     #64748b;
  --shadow:  0 1px 3px rgba(0,0,0,.08), 0 1px 2px rgba(0,0,0,.04);
  --shadow-md: 0 4px 16px rgba(0,0,0,.12);

  --pill-bg:        #f1f5f9;
  --pill-fg:        #334155;
  --pill-hover:     #e2e8f0;
  --pill-active-bg: #0f172a;
  --pill-active-fg: #ffffff;
}
/* ── Dark tokens ──────────────────────────────────────────── */
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0f172a; --bg2: #1e293b; --bg3: #0f172a;
    --border: #334155; --text: #e2e8f0; --muted: #94a3b8; --dim: #94a3b8;
    --shadow: 0 1px 3px rgba(0,0,0,.3); --shadow-md: 0 4px 16px rgba(0,0,0,.45);
    --pill-bg: #1e293b; --pill-fg: #cbd5e1; --pill-hover: #334155;
    --pill-active-bg: #e2e8f0; --pill-active-fg: #0f172a;
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: #0f172a; --bg2: #1e293b; --bg3: #0f172a;
  --border: #334155; --text: #e2e8f0; --muted: #94a3b8; --dim: #94a3b8;
  --shadow: 0 1px 3px rgba(0,0,0,.3); --shadow-md: 0 4px 16px rgba(0,0,0,.45);
  --pill-bg: #1e293b; --pill-fg: #cbd5e1; --pill-hover: #334155;
  --pill-active-bg: #e2e8f0; --pill-active-fg: #0f172a;
  color-scheme: dark;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', system-ui, sans-serif;
  font-size: 14px;
  line-height: 1.5;
  min-height: 100vh;
  padding-left:  max(16px, env(safe-area-inset-left,  0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-top: 0;
  padding-bottom: 32px;
}

/* ── App Header ───────────────────────────────────────────── */
.app-header {
  padding: 24px 0 20px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 20px;
  display: flex;
  align-items: baseline;
  gap: 16px;
  flex-wrap: wrap;
}
.app-header h1 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.3px;
}
.app-header .subtitle {
  color: var(--muted);
  font-size: 13px;
}
.theme-btn {
  margin-left: auto;
  background: var(--pill-bg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 5px 10px;
  color: var(--muted);
  cursor: pointer;
  font-size: 14px;
  font-family: inherit;
}
.theme-btn:hover { background: var(--pill-hover); }

/* ── Dinoz Bar ────────────────────────────────────────────── */
.dinoz-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--bg2);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: var(--shadow);
  flex-wrap: wrap;
  margin-bottom: 16px;
}
.dinoz-bar label {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  white-space: nowrap;
}
.dinoz-bar select {
  background: var(--bg3);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 5px 10px;
  font-size: 13px;
  font-family: inherit;
  min-width: 170px;
  cursor: pointer;
}
.dinoz-bar select:focus { outline: none; border-color: var(--muted); }
.btn {
  background: var(--pill-bg);
  color: var(--pill-fg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 5px 12px;
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
  white-space: nowrap;
  transition: background .15s, border-color .15s, color .15s;
}
.btn:hover { background: var(--pill-hover); }
.btn:disabled { opacity: 0.35; cursor: default; pointer-events: none; }
.btn-danger:hover { border-color: #e74c3c; color: #e74c3c; }
.btn-deblocage:not(:disabled):hover { border-color: #b8860b; color: #b8860b; }
.btn-undo:not(:disabled):hover { border-color: #0e9e8e; color: #0e9e8e; }
.dinoz-sep { width: 1px; height: 20px; background: var(--border); margin: 0 2px; flex-shrink: 0; }
.dinoz-stats {
  font-size: 12px;
  color: var(--muted);
  margin-left: auto;
  white-space: nowrap;
}
.dinoz-stats strong { color: var(--text); font-weight: 600; }

/* ── Tabs ─────────────────────────────────────────────────── */
.tabs {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}
.tab {
  padding: 5px 16px;
  border-radius: 20px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  background: var(--pill-bg);
  border: 1px solid var(--border);
  user-select: none;
  transition: background .15s, box-shadow .15s;
  /* text color set inline by JS */
}
.tab:hover { background: var(--pill-hover); }
.tab.active {
  background: var(--bg2);
  border-color: currentColor;
  box-shadow: 0 0 0 1px currentColor, var(--shadow);
}

/* ── Tree pane ────────────────────────────────────────────── */
.tree-pane {
  display: none;
  padding: 24px;
  overflow: auto;
  background: var(--bg2);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: var(--shadow);
}
.tree-pane.active { display: block; }

.tree-canvas {
  position: relative;
}

/* ── Skill node ──────────────────────────────────────────── */
.snode {
  position: absolute;
  width: 148px;
  padding: 8px 10px;
  border-radius: 7px;
  border: 1.5px solid;
  cursor: default;
  background: var(--bg2);
  transition: box-shadow 0.12s, transform 0.1s, opacity 0.15s, filter 0.15s;
  z-index: 2;
}
.snode:hover {
  z-index: 10;
  transform: scale(1.05);
  box-shadow: 0 0 14px -2px currentColor;
}
.snode .n-name {
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.3;
  text-align: center;
}
.snode .n-meta {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 5px;
  margin-top: 4px;
}
.snode .n-type {
  font-size: 0.6rem;
  padding: 1px 5px;
  border-radius: 3px;
  font-weight: 700;
  color: #000;
  opacity: 0.85;
}
.snode .n-level {
  font-size: 0.6rem;
  color: var(--dim);
}

/* ── Skill tracking states ───────────────────────────────── */
.snode.available { cursor: pointer; }
.snode.learned {
  border-width: 5px;
  filter: brightness(1.1);
  cursor: pointer;
}
.snode.learned::after {
  content: '✓';
  position: absolute;
  top: 3px;
  right: 6px;
  font-size: 0.65rem;
  font-weight: 900;
  opacity: 0.9;
}
.snode.locked {
  opacity: 0.6;
  filter: saturate(0.15);
  cursor: default;
}
.snode.inactive {
  opacity: 0.45;
  filter: saturate(0.2);
  cursor: pointer;
  border-style: dashed !important;
}
@keyframes skillPulse {
  0%, 100% { box-shadow: 0 0 0 0 #e74c3c; }
  50%       { box-shadow: 0 0 22px 8px #e74c3c; }
}
.snode.pulse { animation: skillPulse 1.2s ease-in-out 8; }
.snode.inactive .n-name {
  text-decoration: line-through;
  text-decoration-color: #e67e22;
}
.snode.inactive::after {
  content: '⊘';
  position: absolute;
  top: 3px;
  right: 6px;
  font-size: 0.65rem;
  color: #e67e22;
}

/* ── SVG connector lines ─────────────────────────────────── */
.tree-svg {
  position: absolute;
  top: 0; left: 0;
  pointer-events: none;
  z-index: 1;
}

/* ── Tooltip ─────────────────────────────────────────────── */
#tooltip {
  position: fixed;
  display: none;
  z-index: 200;
  background: var(--bg2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px 16px;
  width: 300px;
  pointer-events: none;
  box-shadow: var(--shadow-md);
}
.tt-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 10px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
}
.tt-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.2;
}
.tt-badge {
  flex-shrink: 0;
  font-size: 0.62rem;
  font-weight: 800;
  padding: 3px 7px;
  border-radius: 4px;
  color: #000;
  margin-top: 2px;
}
.tt-desc {
  font-size: 0.83rem;
  line-height: 1.55;
  color: var(--text);
}
.tt-note {
  display: none;
  font-size: 0.75rem;
  color: var(--dim);
  font-style: italic;
  line-height: 1.4;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
}
.tt-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
  font-size: 0.7rem;
  color: var(--dim);
}
.tt-footer span {
  display: flex;
  align-items: center;
  gap: 3px;
}
.tt-prereq {
  display: none;
  margin-top: 7px;
  font-size: 0.72rem;
  color: var(--dim);
}
.tt-prereq::before { content: '⬆ '; }
.tt-unlocks {
  display: none;
  margin-top: 4px;
  font-size: 0.72rem;
  color: var(--dim);
}
.tt-unlocks::before { content: '⬇ '; }
.tt-learned {
  display: none;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
  font-size: 0.76rem;
  font-weight: 700;
  text-align: center;
}
</style>
</head>
<body>

<div class="app-header">
  <h1>Arbre des Compétences</h1>
  <span class="subtitle">Simulateur de progression · 216 compétences actives</span>
  <button class="theme-btn" onclick="toggleTheme()" title="Basculer le thème">◑</button>
</div>

<div class="dinoz-bar">
  <label>Dinoz</label>
  <select id="dinoz-select"></select>
  <button class="btn" id="btn-add">+ Ajouter</button>
  <button class="btn" id="btn-rename" disabled>✏ Renommer</button>
  <button class="btn btn-danger" id="btn-delete" disabled>✕ Supprimer</button>
  <div class="dinoz-sep"></div>
  <button class="btn" id="btn-export">↓ Exporter</button>
  <button class="btn" id="btn-import">↑ Importer</button>
  <div class="dinoz-sep"></div>
  <button class="btn btn-deblocage" id="btn-deblocage" disabled>⬆ Déblocage compétences suivantes</button>
  <button class="btn btn-undo" id="btn-undo" disabled>↩ Annuler déblocage</button>
  <div class="dinoz-stats" id="dinoz-stats"></div>
</div>

<div class="tabs" id="tabs"></div>
<div id="panes"></div>

<div id="tooltip">
  <div class="tt-head">
    <div class="tt-name" id="tt-name"></div>
    <div class="tt-badge" id="tt-badge"></div>
  </div>
  <div class="tt-desc"    id="tt-desc"></div>
  <div class="tt-note"    id="tt-note"></div>
  <div class="tt-footer">
    <span id="tt-element"></span>
    <span id="tt-level"></span>
    <span id="tt-type-full"></span>
  </div>
  <div class="tt-prereq"  id="tt-prereq"></div>
  <div class="tt-unlocks" id="tt-unlocks"></div>
  <div class="tt-learned" id="tt-learned"></div>
</div>

<script>
// ── Theme ─────────────────────────────────────────────────────────────────────
function getTheme() {
  const a = document.documentElement.getAttribute('data-theme');
  return a || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
}
function toggleTheme() {
  document.documentElement.setAttribute('data-theme', getTheme() === 'dark' ? 'light' : 'dark');
}

// ── Data ──────────────────────────────────────────────────────────────────────
const DATA = """

PART2 = """;

// ── Double skills ─────────────────────────────────────────────────────────────
const CD_UNLOCKS = new Set(DATA.skills.find(s => s.name === 'Compétence double')?.unlocks || []);

// ── Config ────────────────────────────────────────────────────────────────────
const COLORS = {
  'Feu':     '#e74c3c',
  'Bois':    '#27ae60',
  'Eau':     '#2980b9',
  'Foudre':  '#b8860b',
  'Air':     '#0e9e8e',
  'Spécial': '#8e44ad',
};
const TYPE_BG = {
  P: '#f39c12', E: '#3498db', A: '#e74c3c',
  S: '#a855f7', C: '#2ecc71', U: '#e67e22', I: '#8b5cf6',
};

const NODE_W = 148;
const NODE_H = 48;
const H_GAP  = 22;
const V_GAP  = 72;

// ── Tracker ───────────────────────────────────────────────────────────────────
const STORE_KEY = 'dinorpg_tracker';

function loadStore() {
  try { return JSON.parse(localStorage.getItem(STORE_KEY)) || { dinozs: [], activeId: null }; }
  catch { return { dinozs: [], activeId: null }; }
}

function saveStore(s) {
  try { localStorage.setItem(STORE_KEY, JSON.stringify(s)); } catch {}
}

function genId() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

let store = loadStore();

function getActive() {
  return store.dinozs.find(d => d.id === store.activeId) || null;
}

function refreshSelect() {
  const sel = document.getElementById('dinoz-select');
  sel.innerHTML = '<option value="">— Aucun dinoz —</option>';
  [...store.dinozs].sort((a, b) => a.name.localeCompare(b.name, 'fr')).forEach(d => {
    const o = document.createElement('option');
    o.value = d.id;
    o.textContent = d.name;
    sel.appendChild(o);
  });
  sel.value = store.activeId || '';
  const active = getActive();
  document.getElementById('btn-rename').disabled = !active;
  document.getElementById('btn-delete').disabled = !active;
  updateDeblocageBtn();
  refreshStats();
}

function refreshStats() {
  const active = getActive();
  const el = document.getElementById('dinoz-stats');
  if (!active) { el.innerHTML = ''; return; }
  el.innerHTML = `<strong>${active.learned.length}</strong> / ${DATA.skills.length} compétences apprises`;
}

function refreshNodeStyles() {
  const active = getActive();
  const learnedSet = active ? new Set(active.learned) : new Set();
  document.querySelectorAll('.snode').forEach(node => {
    node.classList.remove('learned', 'available', 'locked');
    if (!active) return;
    const name = node.dataset.name;
    const skill = DATA.skills.find(s => s.name === name);
    if (skill?.inactive) return;
    if (learnedSet.has(name)) {
      node.classList.add('learned');
    } else {
      const prereqOk = !skill?.prereq || learnedSet.has(skill.prereq);
      node.classList.add(prereqOk ? 'available' : 'locked');
    }
  });
  refreshStats();
}

function collectDescendants(name, learnedSet) {
  const result = [];
  const queue = [name];
  while (queue.length) {
    const cur = queue.shift();
    DATA.skills
      .filter(s => s.prereq === cur && learnedSet.has(s.name))
      .forEach(s => { result.push(s.name); queue.push(s.name); });
  }
  return result;
}

function toggleSkill(name) {
  const active = getActive();
  if (!active) return;
  const skill = DATA.skills.find(s => s.name === name);
  if (skill?.inactive) return;
  clearUndo();
  if (active.learned.includes(name)) {
    const learnedSet = new Set(active.learned);
    const toRemove = new Set([name, ...collectDescendants(name, learnedSet)]);
    active.learned = active.learned.filter(n => !toRemove.has(n));
  } else {
    const skill = DATA.skills.find(s => s.name === name);
    if (skill?.prereq && !active.learned.includes(skill.prereq)) return;
    active.learned.push(name);
  }
  saveStore(store);
  refreshNodeStyles();
}

// ── Tree build ────────────────────────────────────────────────────────────────
function buildTree(element) {
  const byName = {};
  DATA.skills
    .filter(s => s.element === element)
    .forEach(s => (byName[s.name] = { ...s, _children: [] }));

  // Inject cross-element double skills unlocked by a skill of this element
  DATA.skills
    .filter(s => s.inactive && CD_UNLOCKS.has(s.name) && s.element !== element)
    .forEach(ds => {
      const unlocker = DATA.skills.find(sk => sk.element === element && sk.unlocks && sk.unlocks.includes(ds.name));
      if (unlocker && byName[unlocker.name] && !byName[ds.name]) {
        byName[ds.name] = { ...ds, _children: [], _crossElementParent: unlocker.name };
      }
    });

  const roots = [];
  Object.values(byName).forEach(n => {
    if (n._crossElementParent) {
      byName[n._crossElementParent]._children.push(n);
    } else if (n.prereq && byName[n.prereq]) {
      byName[n.prereq]._children.push(n);
    } else {
      // Double skill with a cross-element prereq: attach under its in-element unlocker if one exists
      if (n.inactive && CD_UNLOCKS.has(n.name)) {
        const inEl = DATA.skills.find(sk => sk.element === element && sk.unlocks && sk.unlocks.includes(n.name) && byName[sk.name]);
        if (inEl) { byName[inEl.name]._children.push(n); return; }
      }
      roots.push(n);
    }
  });

  function sortTree(n) {
    n._children.sort((a, b) => {
      const al = typeof a.level === 'number' ? a.level : 99;
      const bl = typeof b.level === 'number' ? b.level : 99;
      return al - bl || a.name.localeCompare(b.name);
    });
    n._children.forEach(sortTree);
  }
  roots.sort((a, b) => {
    const al = typeof a.level === 'number' ? a.level : 99;
    const bl = typeof b.level === 'number' ? b.level : 99;
    return al - bl || a.name.localeCompare(b.name);
  });
  roots.forEach(sortTree);
  return roots;
}

function calcWidth(node) {
  if (node._children.length === 0) { node._leafW = 1; return; }
  node._children.forEach(calcWidth);
  node._leafW = node._children.reduce((s, c) => s + c._leafW, 0);
}

function assignX(node, leafBase) {
  if (node._children.length === 0) {
    node._x = (leafBase + 0.5) * (NODE_W + H_GAP);
    return;
  }
  let off = leafBase;
  node._children.forEach(c => {
    assignX(c, off);
    off += c._leafW;
  });
  const first = node._children[0];
  const last  = node._children[node._children.length - 1];
  node._x = (first._x + last._x) / 2;
}

function layoutForest(roots) {
  let offset = 0;
  roots.forEach(r => {
    calcWidth(r);
    assignX(r, offset);
    offset += r._leafW;
  });
  const all = [];
  function collect(n, depth) {
    n._depth = depth;
    all.push(n);
    n._children.forEach(c => collect(c, depth + 1));
  }
  roots.forEach(r => collect(r, 0));
  return all;
}

// ── Render ────────────────────────────────────────────────────────────────────
function renderTree(element) {
  const roots = buildTree(element);
  if (!roots.length) return document.createElement('div');

  const nodes  = layoutForest(roots);
  const color  = COLORS[element] || '#888';
  const nodeY  = n => n._depth * (NODE_H + V_GAP) + 12;
  const maxD   = Math.max(...nodes.map(n => n._depth));
  const maxX   = Math.max(...nodes.map(n => n._x));
  const totalW = maxX + NODE_W / 2 + 20;
  const totalH = (maxD + 1) * (NODE_H + V_GAP) + 12;

  const wrap = document.createElement('div');
  wrap.className = 'tree-canvas';
  wrap.style.width  = totalW + 'px';
  wrap.style.height = totalH + 'px';

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.classList.add('tree-svg');
  svg.setAttribute('width',  totalW);
  svg.setAttribute('height', totalH);

  nodes.forEach(n => n._children.forEach(c => {
    const x1 = n._x, y1 = nodeY(n) + NODE_H;
    const x2 = c._x, y2 = nodeY(c);
    const my = (y1 + y2) / 2;
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', `M${x1},${y1} C${x1},${my} ${x2},${my} ${x2},${y2}`);
    p.setAttribute('stroke', color);
    p.setAttribute('stroke-width', '1.5');
    p.setAttribute('fill', 'none');
    p.setAttribute('opacity', '0.35');
    svg.appendChild(p);
  }));
  wrap.appendChild(svg);

  nodes.forEach(n => {
    const el = document.createElement('div');
    el.className = 'snode' + (n.inactive ? ' inactive' : '');
    el.dataset.name   = n.name;
    el.style.left        = (n._x - NODE_W / 2) + 'px';
    el.style.top         = nodeY(n) + 'px';
    el.style.width       = NODE_W + 'px';
    el.style.borderColor = color;
    el.style.color       = color;

    const levelStr = typeof n.level === 'number' ? `Niv.${n.level}` : n.level;
    el.innerHTML = `
      <div class="n-name">${n.name}</div>
      <div class="n-meta">
        <span class="n-type" style="background:${TYPE_BG[n.type] || '#888'}">${n.type}</span>
        <span class="n-level">${levelStr}</span>
      </div>`;

    el.addEventListener('mouseenter', e => showTip(n, e));
    el.addEventListener('mousemove',  e => moveTip(e));
    el.addEventListener('mouseleave', hideTip);
    el.addEventListener('click', () => {
      if (n.inactive && CD_UNLOCKS.has(n.name)) navigateToDouble(n);
      else toggleSkill(n.name);
    });
    wrap.appendChild(el);
  });

  return wrap;
}

// ── Tooltip ───────────────────────────────────────────────────────────────────
const tip = document.getElementById('tooltip');

function showTip(s, e) {
  const color = COLORS[s.element] || '#888';

  document.getElementById('tt-name').textContent  = s.name;
  document.getElementById('tt-name').style.color  = color;

  const badge = document.getElementById('tt-badge');
  badge.textContent      = s.type;
  badge.style.background = TYPE_BG[s.type] || '#888';

  document.getElementById('tt-desc').textContent = s.description;

  const noteEl = document.getElementById('tt-note');
  const noteText = s.inactive ? '⊘ Non disponible actuellement (PNJ Mmex désactivé)' : (s.note || '');
  noteEl.style.display = noteText ? 'block' : 'none';
  noteEl.textContent   = noteText;

  const lvlStr = typeof s.level === 'number' ? `Niveau ${s.level}` : s.level;
  document.getElementById('tt-element').textContent   = '🔹 ' + s.element;
  document.getElementById('tt-level').textContent     = '📊 ' + lvlStr;
  document.getElementById('tt-type-full').textContent = '⚡ ' + s.type_label;

  const pre = document.getElementById('tt-prereq');
  const unlockers = DATA.skills.filter(sk => sk.unlocks && sk.unlocks.includes(s.name));
  const isDoubleSkill = unlockers.some(sk => sk.name === 'Compétence double');
  if (isDoubleSkill) {
    const others = unlockers.filter(sk => sk.name !== 'Compétence double' && sk.name !== s.prereq);
    const other = others[0] || DATA.skills.find(sk => sk.name === s.prereq);
    pre.style.display = 'block';
    pre.textContent = 'Compétence double débloquée avec ' + (other ? other.name + ' (' + other.element + ')' : '—');
  } else if (unlockers.length) {
    pre.style.display = 'block';
    pre.textContent = 'Débloquée par : ' + unlockers.map(sk => sk.name).join(', ');
  } else {
    pre.style.display = 'none';
  }

  const unl = document.getElementById('tt-unlocks');
  if (s.unlocks && s.unlocks.length) {
    unl.style.display = 'block';
    unl.textContent   = 'Débloque : ' + s.unlocks.join(', ');
  } else {
    unl.style.display = 'none';
  }

  const learnedEl = document.getElementById('tt-learned');
  const active = getActive();
  if (active) {
    learnedEl.style.display = 'block';
    if (active.learned.includes(s.name)) {
      learnedEl.style.color = '#2ecc71';
      learnedEl.textContent = '✓ Apprise — clic pour retirer';
    } else {
      const prereqOk = !s.prereq || active.learned.includes(s.prereq);
      if (prereqOk) {
        learnedEl.style.color = 'var(--dim)';
        learnedEl.textContent = '○ Disponible — clic pour marquer apprise';
      } else {
        learnedEl.style.color = '#e74c3c';
        learnedEl.textContent = '🔒 Verrouillée — prérequis : ' + s.prereq;
      }
    }
  } else {
    learnedEl.style.display = 'none';
  }

  tip.style.display = 'block';
  moveTip(e);
}

function moveTip(e) {
  const pad = 16;
  let x = e.clientX + pad;
  let y = e.clientY + pad;
  if (x + tip.offsetWidth  > window.innerWidth  - 8) x = e.clientX - tip.offsetWidth  - pad;
  if (y + tip.offsetHeight > window.innerHeight - 8) y = e.clientY - tip.offsetHeight - pad;
  tip.style.left = x + 'px';
  tip.style.top  = y + 'px';
}

function hideTip() { tip.style.display = 'none'; }

// ── Double skill navigation ───────────────────────────────────────────────────
function navigateToDouble(n) {
  // Determine target element tab
  let targetEl;
  if (n._crossElementParent) {
    // We're in a cross-element tab → go back to native element
    targetEl = n.element;
  } else {
    // We're in native tab → find the cross-element unlocker (not CD, different element)
    const crossUnlocker = DATA.skills.find(sk =>
      sk.element !== n.element &&
      sk.name !== 'Compétence double' &&
      sk.unlocks && sk.unlocks.includes(n.name)
    );
    targetEl = crossUnlocker ? crossUnlocker.element : 'Spécial';
  }
  hideTip();
  switchTab(targetEl);
  requestAnimationFrame(() => {
    const pane = document.getElementById('pane-' + targetEl);
    const node = Array.from(pane.querySelectorAll('.snode')).find(el => el.dataset.name === n.name);
    if (!node) return;
    node.scrollIntoView({ behavior: 'smooth', block: 'center' });
    node.classList.remove('pulse');
    void node.offsetWidth; // force reflow to restart animation
    node.classList.add('pulse');
    setTimeout(() => node.classList.remove('pulse'), 9600);
  });
}

// ── Tabs ──────────────────────────────────────────────────────────────────────
const tabsEl   = document.getElementById('tabs');
const panesEl  = document.getElementById('panes');
const rendered = {};
let currentElement = DATA.meta.elements[0];

DATA.meta.elements.forEach((el, i) => {
  const tab = document.createElement('div');
  tab.className = 'tab' + (i === 0 ? ' active' : '');
  tab.dataset.el = el;
  tab.textContent = el;
  tab.style.color = COLORS[el] || '#888';
  tab.addEventListener('click', () => switchTab(el));
  tabsEl.appendChild(tab);

  const pane = document.createElement('div');
  pane.className = 'tree-pane' + (i === 0 ? ' active' : '');
  pane.id = 'pane-' + el;
  panesEl.appendChild(pane);
});

let undoSnapshot = null;

function clearUndo() {
  undoSnapshot = null;
  document.getElementById('btn-undo').disabled = true;
}

function armUndo(snapshot) {
  undoSnapshot = snapshot;
  document.getElementById('btn-undo').disabled = false;
}

function updateDeblocageBtn() {
  document.getElementById('btn-deblocage').disabled = !getActive();
}

function switchTab(el) {
  currentElement = el;
  clearUndo();
  document.querySelectorAll('.tab')      .forEach(t => t.classList.toggle('active', t.dataset.el === el));
  document.querySelectorAll('.tree-pane').forEach(p => p.classList.toggle('active', p.id === 'pane-' + el));
  if (!rendered[el]) {
    document.getElementById('pane-' + el).appendChild(renderTree(el));
    rendered[el] = true;
    refreshNodeStyles();
  }
}

// ── Dinoz Bar Handlers ────────────────────────────────────────────────────────
document.getElementById('dinoz-select').addEventListener('change', e => {
  store.activeId = e.target.value || null;
  clearUndo();
  saveStore(store);
  refreshSelect();
  refreshNodeStyles();
});

document.getElementById('btn-add').addEventListener('click', () => {
  const name = prompt('Nom du dinoz :')?.trim();
  if (!name) return;
  const d = { id: genId(), name, learned: [] };
  store.dinozs.push(d);
  store.activeId = d.id;
  saveStore(store);
  refreshSelect();
  refreshNodeStyles();
});

document.getElementById('btn-rename').addEventListener('click', () => {
  const active = getActive();
  if (!active) return;
  const name = prompt('Nouveau nom :', active.name)?.trim();
  if (!name || name === active.name) return;
  active.name = name;
  saveStore(store);
  refreshSelect();
});

document.getElementById('btn-delete').addEventListener('click', () => {
  const active = getActive();
  if (!active) return;
  if (!confirm(`Supprimer "${active.name}" et toute sa progression ?`)) return;
  store.dinozs  = store.dinozs.filter(d => d.id !== active.id);
  store.activeId = store.dinozs[0]?.id || null;
  saveStore(store);
  refreshSelect();
  refreshNodeStyles();
});

document.getElementById('btn-export').addEventListener('click', () => {
  const blob = new Blob([JSON.stringify(store, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'dinorpg_progression.json';
  a.click();
});

document.getElementById('btn-import').addEventListener('click', () => {
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = '.json,application/json';
  input.onchange = e => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = ev => {
      try {
        const imported = JSON.parse(ev.target.result);
        if (!Array.isArray(imported.dinozs)) throw new Error();
        store = imported;
        saveStore(store);
        refreshSelect();
        refreshNodeStyles();
      } catch { alert('Fichier invalide.'); }
    };
    reader.readAsText(file);
  };
  input.click();
});

document.getElementById('btn-deblocage').addEventListener('click', () => {
  const active = getActive();
  if (!active) return;
  const learnedSet = new Set(active.learned);
  const gained = DATA.skills
    .filter(s => s.element === currentElement
              && !learnedSet.has(s.name)
              && (!s.prereq || learnedSet.has(s.prereq)));
  if (!gained.length) return;
  const snapshot = [...active.learned];
  gained.forEach(s => active.learned.push(s.name));
  saveStore(store);
  refreshNodeStyles();
  armUndo(snapshot);
});

document.getElementById('btn-undo').addEventListener('click', () => {
  const active = getActive();
  if (!active || !undoSnapshot) return;
  active.learned = undoSnapshot;
  saveStore(store);
  clearUndo();
  refreshNodeStyles();
});

refreshSelect();
switchTab(DATA.meta.elements[0]);
</script>
</body>
</html>"""

html = PART1 + json_str + PART2

out = HERE / "dinorpg_arbre.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(html)

total  = len(data["skills"])
active = sum(1 for s in data["skills"] if not s.get("inactive"))
print(f"\u2713 {out} g\u00e9n\u00e9r\u00e9 ({active} comp\u00e9tences actives, {total} total)")
