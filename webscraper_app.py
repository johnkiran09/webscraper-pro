"""
WebScraper Pro — Single File Full Stack App
Backend: Flask + BeautifulSoup
Frontend: HTML/CSS/JS (embedded)
Run: python webscraper_app.py
Open: http://localhost:5000
"""

from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import json

app = Flask(__name__)
CORS(app)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WebScraper Pro</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #080C12;
    --surface: #0E1520;
    --card: #141D2B;
    --border: #1E2D42;
    --accent: #00E5FF;
    --accent2: #7C3AED;
    --text: #E8EDF5;
    --muted: #6B7FA0;
    --success: #00D68F;
    --warn: #FFB800;
    --danger: #FF4757;
    --font-head: 'Syne', sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
  }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-head);
    min-height: 100vh;
    overflow-x: hidden;
  }

  /* Grid background */
  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
      linear-gradient(var(--border) 1px, transparent 1px),
      linear-gradient(90deg, var(--border) 1px, transparent 1px);
    background-size: 40px 40px;
    opacity: 0.3;
    pointer-events: none;
    z-index: 0;
  }

  .glow-orb {
    position: fixed;
    width: 600px; height: 600px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(0,229,255,0.06) 0%, transparent 70%);
    top: -200px; right: -200px;
    pointer-events: none;
    z-index: 0;
  }
  .glow-orb2 {
    position: fixed;
    width: 400px; height: 400px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(124,58,237,0.07) 0%, transparent 70%);
    bottom: -100px; left: -100px;
    pointer-events: none;
    z-index: 0;
  }

  .container {
    position: relative;
    z-index: 1;
    max-width: 1100px;
    margin: 0 auto;
    padding: 40px 24px;
  }

  /* Header */
  .header {
    text-align: center;
    margin-bottom: 48px;
  }
  .badge {
    display: inline-block;
    font-family: var(--font-mono);
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--accent);
    border: 1px solid rgba(0,229,255,0.3);
    padding: 4px 14px;
    border-radius: 20px;
    margin-bottom: 16px;
  }
  .header h1 {
    font-size: clamp(36px, 6vw, 72px);
    font-weight: 800;
    line-height: 1;
    letter-spacing: -2px;
    background: linear-gradient(135deg, #fff 30%, var(--accent) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 12px;
  }
  .header p {
    color: var(--muted);
    font-size: 15px;
    font-weight: 400;
    font-family: var(--font-mono);
  }

  /* Input area */
  .input-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 32px;
    display: flex;
    gap: 12px;
    align-items: center;
  }
  .url-icon {
    color: var(--accent);
    font-size: 22px;
    flex-shrink: 0;
  }
  #urlInput {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text);
    font-family: var(--font-mono);
    font-size: 14px;
    padding: 4px 0;
    caret-color: var(--accent);
  }
  #urlInput::placeholder { color: var(--muted); }
  #scrapeBtn {
    background: var(--accent);
    color: #000;
    border: none;
    border-radius: 10px;
    padding: 12px 28px;
    font-family: var(--font-head);
    font-weight: 600;
    font-size: 14px;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
    letter-spacing: 0.5px;
  }
  #scrapeBtn:hover { background: #fff; transform: translateY(-1px); }
  #scrapeBtn:active { transform: translateY(0); }
  #scrapeBtn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

  /* Progress bar */
  .progress-bar {
    height: 2px;
    background: var(--border);
    border-radius: 2px;
    margin-bottom: 28px;
    overflow: hidden;
    display: none;
  }
  .progress-bar.active { display: block; }
  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent2), var(--accent));
    border-radius: 2px;
    width: 0%;
    transition: width 0.3s ease;
    animation: shimmer 1.5s infinite;
  }
  @keyframes shimmer {
    0% { opacity: 1; } 50% { opacity: 0.7; } 100% { opacity: 1; }
  }

  /* Stats bar */
  .stats-bar {
    display: none;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 12px;
    margin-bottom: 32px;
  }
  .stats-bar.visible { display: grid; }
  .stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
  }
  .stat-value {
    font-size: 28px;
    font-weight: 800;
    color: var(--accent);
    line-height: 1;
    margin-bottom: 4px;
  }
  .stat-label {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
  }

  /* Tab navigation */
  .tabs {
    display: none;
    gap: 4px;
    margin-bottom: 20px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 6px;
  }
  .tabs.visible { display: flex; flex-wrap: wrap; }
  .tab-btn {
    flex: 1;
    background: transparent;
    border: none;
    color: var(--muted);
    font-family: var(--font-head);
    font-size: 13px;
    font-weight: 600;
    padding: 10px 16px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
  }
  .tab-btn.active {
    background: var(--card);
    color: var(--accent);
    border: 1px solid var(--border);
  }
  .tab-btn:hover:not(.active) { color: var(--text); }

  /* Panels */
  .panel { display: none; }
  .panel.active { display: block; }

  /* Meta panel */
  .meta-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 16px;
  }
  .meta-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 20px;
  }
  .meta-key {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
  }
  .meta-val {
    font-size: 14px;
    color: var(--text);
    word-break: break-all;
    line-height: 1.5;
  }

  /* Text panel */
  .text-section {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 16px;
  }
  .section-label {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--accent2);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
  }
  .heading-item {
    padding: 8px 0;
    border-bottom: 1px solid var(--border);
    font-size: 14px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
  }
  .heading-item:last-child { border-bottom: none; }
  .htag {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--accent);
    background: rgba(0,229,255,0.08);
    border: 1px solid rgba(0,229,255,0.2);
    padding: 2px 8px;
    border-radius: 4px;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .para-item {
    padding: 10px 0;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
    line-height: 1.7;
    color: #A0B0C8;
  }
  .para-item:last-child { border-bottom: none; }

  /* Images panel */
  .images-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 16px;
  }
  .img-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    transition: transform 0.2s, border-color 0.2s;
    cursor: pointer;
  }
  .img-card:hover { transform: translateY(-2px); border-color: var(--accent); }
  .img-card img {
    width: 100%;
    height: 160px;
    object-fit: cover;
    display: block;
    background: var(--card);
  }
  .img-card img[src=""] { display: none; }
  .img-info {
    padding: 10px 12px;
  }
  .img-alt {
    font-family: var(--font-mono);
    font-size: 11px;
    color: var(--muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 4px;
  }
  .img-src {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--accent2);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Links panel */
  .links-list {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
  }
  .link-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 20px;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
    transition: background 0.15s;
  }
  .link-item:last-child { border-bottom: none; }
  .link-item:hover { background: var(--card); }
  .link-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--accent);
    flex-shrink: 0;
  }
  .link-dot.ext { background: var(--accent2); }
  .link-text {
    flex: 1;
    color: var(--text);
    text-decoration: none;
    word-break: break-all;
    font-family: var(--font-mono);
  }
  .link-text:hover { color: var(--accent); }
  .link-badge {
    font-size: 10px;
    padding: 2px 8px;
    border-radius: 4px;
    font-family: var(--font-mono);
    white-space: nowrap;
  }
  .link-badge.int { background: rgba(0,229,255,0.08); color: var(--accent); border: 1px solid rgba(0,229,255,0.2); }
  .link-badge.ext { background: rgba(124,58,237,0.1); color: #A78BFA; border: 1px solid rgba(124,58,237,0.3); }

  /* Raw data panel */
  .raw-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    font-family: var(--font-mono);
    font-size: 12px;
    color: #7DD3FC;
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 500px;
    overflow-y: auto;
    line-height: 1.8;
  }

  /* Download bar */
  .download-bar {
    display: none;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 24px;
    padding-top: 20px;
    border-top: 1px solid var(--border);
  }
  .download-bar.visible { display: flex; flex-wrap: wrap; }
  .dl-btn {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
    font-family: var(--font-mono);
    font-size: 12px;
    padding: 8px 18px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
  }
  .dl-btn:hover { border-color: var(--accent); color: var(--accent); }

  /* Error */
  .error-box {
    display: none;
    background: rgba(255,71,87,0.08);
    border: 1px solid rgba(255,71,87,0.3);
    border-radius: 12px;
    padding: 20px 24px;
    font-family: var(--font-mono);
    font-size: 13px;
    color: var(--danger);
    margin-bottom: 24px;
  }
  .error-box.visible { display: block; }

  /* Empty state */
  .empty {
    text-align: center;
    padding: 60px 20px;
    color: var(--muted);
  }
  .empty-icon { font-size: 48px; margin-bottom: 12px; opacity: 0.3; }
  .empty p { font-family: var(--font-mono); font-size: 13px; }

  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: var(--surface); }
  ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

  @media (max-width: 600px) {
    .input-card { flex-direction: column; }
    #scrapeBtn { width: 100%; }
  }
</style>
</head>
<body>
<div class="glow-orb"></div>
<div class="glow-orb2"></div>

<div class="container">
  <div class="header">
    <div class="badge">v1.0 — Data Extraction Tool</div>
    <h1>WebScraper Pro</h1>
    <p>Paste any URL → Extract text, images, links & metadata instantly</p>
  </div>

  <div class="input-card">
    <span class="url-icon">⬡</span>
    <input type="text" id="urlInput" placeholder="https://example.com — paste any URL here..." />
    <button id="scrapeBtn" onclick="startScrape()">Extract →</button>
  </div>

  <div class="progress-bar" id="progressBar">
    <div class="progress-fill" id="progressFill"></div>
  </div>

  <div class="error-box" id="errorBox"></div>

  <div class="stats-bar" id="statsBar">
    <div class="stat-card"><div class="stat-value" id="s-images">0</div><div class="stat-label">Images</div></div>
    <div class="stat-card"><div class="stat-value" id="s-links">0</div><div class="stat-label">Links</div></div>
    <div class="stat-card"><div class="stat-value" id="s-headings">0</div><div class="stat-label">Headings</div></div>
    <div class="stat-card"><div class="stat-value" id="s-paras">0</div><div class="stat-label">Paragraphs</div></div>
    <div class="stat-card"><div class="stat-value" id="s-words">0</div><div class="stat-label">Words</div></div>
  </div>

  <div class="tabs" id="tabBar">
    <button class="tab-btn active" onclick="switchTab('meta', this)">Meta</button>
    <button class="tab-btn" onclick="switchTab('text', this)">Text</button>
    <button class="tab-btn" onclick="switchTab('images', this)">Images</button>
    <button class="tab-btn" onclick="switchTab('links', this)">Links</button>
    <button class="tab-btn" onclick="switchTab('raw', this)">Raw JSON</button>
  </div>

  <div id="panel-meta" class="panel active"></div>
  <div id="panel-text" class="panel"></div>
  <div id="panel-images" class="panel"></div>
  <div id="panel-links" class="panel"></div>
  <div id="panel-raw" class="panel"></div>

  <div class="download-bar" id="downloadBar">
    <button class="dl-btn" onclick="downloadJSON()">↓ JSON</button>
    <button class="dl-btn" onclick="downloadCSV()">↓ CSV (links)</button>
    <button class="dl-btn" onclick="downloadTXT()">↓ TXT (text)</button>
  </div>
</div>

<script>
let scrapedData = null;

async function startScrape() {
  const url = document.getElementById('urlInput').value.trim();
  if (!url) return alert('Please enter a URL');

  const btn = document.getElementById('scrapeBtn');
  const progress = document.getElementById('progressBar');
  const fill = document.getElementById('progressFill');
  const errBox = document.getElementById('errorBox');

  btn.disabled = true;
  btn.textContent = 'Extracting...';
  errBox.classList.remove('visible');
  progress.classList.add('active');

  // Animate progress bar
  let pct = 0;
  const tick = setInterval(() => {
    pct = Math.min(pct + Math.random() * 15, 85);
    fill.style.width = pct + '%';
  }, 300);

  try {
    const res = await fetch('/scrape', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    const data = await res.json();

    clearInterval(tick);
    fill.style.width = '100%';

    if (!res.ok || data.error) {
      throw new Error(data.error || 'Scrape failed');
    }

    scrapedData = data;
    renderResults(data);

  } catch (e) {
    clearInterval(tick);
    errBox.textContent = '⚠ ' + e.message;
    errBox.classList.add('visible');
  } finally {
    setTimeout(() => {
      progress.classList.remove('active');
      fill.style.width = '0%';
    }, 600);
    btn.disabled = false;
    btn.textContent = 'Extract →';
  }
}

function renderResults(d) {
  // Stats
  document.getElementById('s-images').textContent = d.images.length;
  document.getElementById('s-links').textContent = d.links.length;
  document.getElementById('s-headings').textContent = d.headings.length;
  document.getElementById('s-paras').textContent = d.paragraphs.length;
  document.getElementById('s-words').textContent = d.word_count.toLocaleString();
  document.getElementById('statsBar').classList.add('visible');
  document.getElementById('tabBar').classList.add('visible');
  document.getElementById('downloadBar').classList.add('visible');

  renderMeta(d);
  renderText(d);
  renderImages(d);
  renderLinks(d);
  renderRaw(d);
}

function renderMeta(d) {
  const m = d.meta;
  const fields = [
    ['Title', m.title],
    ['Description', m.description],
    ['Keywords', m.keywords],
    ['Author', m.author],
    ['OG Title', m.og_title],
    ['OG Description', m.og_description],
    ['OG Image', m.og_image],
    ['Canonical URL', m.canonical],
    ['Language', m.language],
    ['Charset', m.charset],
    ['Favicon', m.favicon],
    ['Status Code', d.status_code],
    ['Content-Type', d.content_type],
    ['Page URL', d.url],
  ];
  const html = '<div class="meta-grid">' +
    fields.filter(f => f[1]).map(([k, v]) =>
      `<div class="meta-item"><div class="meta-key">${k}</div><div class="meta-val">${esc(String(v))}</div></div>`
    ).join('') + '</div>';
  document.getElementById('panel-meta').innerHTML = html || empty('No metadata found');
}

function renderText(d) {
  let html = '';
  if (d.headings.length) {
    html += '<div class="text-section"><div class="section-label">Headings (' + d.headings.length + ')</div>';
    html += d.headings.map(h =>
      `<div class="heading-item"><span class="htag">${esc(h.tag.toUpperCase())}</span>${esc(h.text)}</div>`
    ).join('');
    html += '</div>';
  }
  if (d.paragraphs.length) {
    html += '<div class="text-section"><div class="section-label">Paragraphs (' + d.paragraphs.length + ')</div>';
    html += d.paragraphs.map(p =>
      `<div class="para-item">${esc(p)}</div>`
    ).join('');
    html += '</div>';
  }
  document.getElementById('panel-text').innerHTML = html || empty('No text content extracted');
}

function renderImages(d) {
  if (!d.images.length) {
    document.getElementById('panel-images').innerHTML = empty('No images found');
    return;
  }
  const html = '<div class="images-grid">' +
    d.images.map(img =>
      `<div class="img-card" onclick="window.open('${esc(img.src)}','_blank')">
        <img src="${esc(img.src)}" alt="${esc(img.alt)}" loading="lazy"
          onerror="this.parentElement.parentElement.style.display='none'"/>
        <div class="img-info">
          <div class="img-alt">${esc(img.alt || 'No alt text')}</div>
          <div class="img-src">${esc(img.src.split('/').pop().substring(0,40))}</div>
        </div>
      </div>`
    ).join('') + '</div>';
  document.getElementById('panel-images').innerHTML = html;
}

function renderLinks(d) {
  if (!d.links.length) {
    document.getElementById('panel-links').innerHTML = empty('No links found');
    return;
  }
  const html = '<div class="links-list">' +
    d.links.map(l =>
      `<div class="link-item">
        <div class="link-dot ${l.external ? 'ext' : ''}"></div>
        <a href="${esc(l.href)}" target="_blank" class="link-text">${esc(l.text || l.href)}</a>
        <span class="link-badge ${l.external ? 'ext' : 'int'}">${l.external ? 'external' : 'internal'}</span>
      </div>`
    ).join('') + '</div>';
  document.getElementById('panel-links').innerHTML = html;
}

function renderRaw(d) {
  document.getElementById('panel-raw').innerHTML =
    `<pre class="raw-box">${esc(JSON.stringify(d, null, 2))}</pre>`;
}

function switchTab(name, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('panel-' + name).classList.add('active');
  btn.classList.add('active');
}

function empty(msg) {
  return `<div class="empty"><div class="empty-icon">◯</div><p>${msg}</p></div>`;
}

function esc(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function downloadJSON() {
  download('scraped_data.json', JSON.stringify(scrapedData, null, 2), 'application/json');
}
function downloadCSV() {
  const rows = [['Text','URL','Type'],
    ...scrapedData.links.map(l => [l.text, l.href, l.external ? 'external' : 'internal'])];
  download('links.csv', rows.map(r => r.map(c => '"' + String(c).replace(/"/g,'""') + '"').join(',')).join('\\n'), 'text/csv');
}
function downloadTXT() {
  const t = [
    'TITLE: ' + (scrapedData.meta.title || ''),
    '', '=== HEADINGS ===',
    ...scrapedData.headings.map(h => '[' + h.tag + '] ' + h.text),
    '', '=== PARAGRAPHS ===',
    ...scrapedData.paragraphs
  ].join('\\n');
  download('text_content.txt', t, 'text/plain');
}
function download(name, content, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([content], {type}));
  a.download = name;
  a.click();
}

document.getElementById('urlInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') startScrape();
});
</script>
</body>
</html>"""


# ─── Backend scraping logic ───────────────────────────────────────────────────

def extract_meta(soup, base_url):
    def g(sel, attr=None):
        el = soup.select_one(sel)
        if not el:
            return ""
        return el.get(attr, "").strip() if attr else el.get_text(strip=True)

    favicon = ""
    for rel in ["shortcut icon", "icon", "apple-touch-icon"]:
        el = soup.find("link", rel=rel)
        if el and el.get("href"):
            favicon = urljoin(base_url, el["href"])
            break

    lang = soup.find("html")
    return {
        "title": g("title") or g("meta[property='og:title']", "content"),
        "description": g("meta[name='description']", "content") or g("meta[property='og:description']", "content"),
        "keywords": g("meta[name='keywords']", "content"),
        "author": g("meta[name='author']", "content"),
        "og_title": g("meta[property='og:title']", "content"),
        "og_description": g("meta[property='og:description']", "content"),
        "og_image": g("meta[property='og:image']", "content"),
        "canonical": g("link[rel='canonical']", "href"),
        "language": lang.get("lang", "") if lang else "",
        "charset": (soup.find("meta", charset=True) or {}).get("charset", ""),
        "favicon": favicon,
    }


def extract_images(soup, base_url):
    imgs = []
    seen = set()
    for tag in soup.find_all("img"):
        src = tag.get("src") or tag.get("data-src") or tag.get("data-lazy-src", "")
        if not src:
            continue
        src = urljoin(base_url, src)
        if src in seen or src.startswith("data:"):
            continue
        seen.add(src)
        imgs.append({"src": src, "alt": tag.get("alt", ""), "title": tag.get("title", "")})

    # Also grab background images from CSS (simple inline style)
    for tag in soup.find_all(style=True):
        match = re.search(r'url\(["\']?(https?://[^"\')\s]+)["\']?\)', tag.get("style", ""))
        if match:
            src = match.group(1)
            if src not in seen:
                seen.add(src)
                imgs.append({"src": src, "alt": "", "title": ""})

    return imgs


def extract_links(soup, base_url):
    links = []
    seen = set()
    base_domain = urlparse(base_url).netloc

    for tag in soup.find_all("a", href=True):
        href = tag["href"].strip()
        if not href or href.startswith("javascript:") or href.startswith("#"):
            continue
        full_href = urljoin(base_url, href)
        if full_href in seen:
            continue
        seen.add(full_href)
        is_ext = urlparse(full_href).netloc != base_domain
        links.append({
            "text": tag.get_text(strip=True)[:80],
            "href": full_href,
            "external": is_ext
        })

    return links


def extract_text(soup):
    headings = []
    for tag in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
        text = tag.get_text(strip=True)
        if text:
            headings.append({"tag": tag.name, "text": text[:200]})

    paragraphs = []
    for p in soup.find_all("p"):
        text = p.get_text(strip=True)
        if len(text) > 30:
            paragraphs.append(text[:500])

    return headings, paragraphs


@app.route("/")
def index():
    return Response(HTML_PAGE, mimetype="text/html")


@app.route("/scrape", methods=["POST"])
def scrape():
    body = request.get_json(force=True)
    url = (body.get("url") or "").strip()

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
    except requests.exceptions.SSLError:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True, verify=False)
        except Exception as e:
            return jsonify({"error": f"Connection failed: {str(e)}"}), 502
    except Exception as e:
        return jsonify({"error": f"Failed to fetch URL: {str(e)}"}), 502

    content_type = resp.headers.get("Content-Type", "")
    if "html" not in content_type and len(resp.content) > 0:
        if not content_type.startswith("text/"):
            return jsonify({"error": f"Non-HTML content ({content_type}). This tool extracts from web pages."}), 400

    soup = BeautifulSoup(resp.text, "lxml")

    # Remove noisy tags
    for tag in soup(["script", "style", "noscript", "svg", "iframe", "nav", "footer", "header"]):
        tag.decompose()

    meta = extract_meta(BeautifulSoup(resp.text, "lxml"), url)
    images = extract_images(BeautifulSoup(resp.text, "lxml"), url)
    links = extract_links(soup, url)
    headings, paragraphs = extract_text(soup)

    full_text = " ".join(soup.get_text(" ", strip=True).split())
    word_count = len(full_text.split())

    return jsonify({
        "url": url,
        "status_code": resp.status_code,
        "content_type": content_type,
        "meta": meta,
        "headings": headings,
        "paragraphs": paragraphs[:50],
        "images": images[:60],
        "links": links[:100],
        "word_count": word_count,
    })


if __name__ == "__main__":
    print("\n" + "="*50)
    print("  WebScraper Pro — by Patnana Janaki Ramudu")
    print("  Open: http://localhost:5000")
    print("="*50 + "\n")
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
