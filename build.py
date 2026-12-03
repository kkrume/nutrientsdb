#!/usr/bin/env python3
"""Генератор на статичен повеќејазичен сајт за GitHub Pages (без Google Apps Script)."""
import json, html, shutil, datetime
from pathlib import Path

BASE_URL = "https://kkrume.github.io/nutrientsdb"   # <-- сменете при свој домен (без / на крајот)
CUSTOM_DOMAIN = False   # True само ако користите свој домен -> генерира CNAME
OUT = Path("dist")
LANGS = ["EN","MK","SQ","DE","FR","ES","IT","BG","SR","HR","TR","EL"]
LOCALE = {"EN":"en_US","MK":"mk_MK","SQ":"sq_AL","DE":"de_DE","FR":"fr_FR","ES":"es_ES",
          "IT":"it_IT","BG":"bg_BG","SR":"sr_RS","HR":"hr_HR","TR":"tr_TR","EL":"el_GR"}

T = json.load(open("translations.json", encoding="utf-8"))

# Пораки за пребарувањето (претходно беа само на англиски)
S = {
 "EN":("Enter a search term.","Searching for"),
 "MK":("Внесете збор за пребарување.","Пребарување за"),
 "SQ":("Shkruani një term kërkimi.","Duke kërkuar për"),
 "DE":("Bitte Suchbegriff eingeben.","Suche nach"),
 "FR":("Entrez un terme de recherche.","Recherche de"),
 "ES":("Ingrese un término de búsqueda.","Buscando"),
 "IT":("Inserisci un termine di ricerca.","Ricerca di"),
 "BG":("Въведете дума за търсене.","Търсене на"),
 "SR":("Unesite pojam za pretragu.","Pretraga za"),
 "HR":("Unesite pojam za pretraživanje.","Pretraživanje za"),
 "TR":("Bir arama terimi girin.","Aranıyor"),
 "EL":("Εισάγετε όρο αναζήτησης.","Αναζήτηση για"),
}

def url(l):  return f"{BASE_URL}/" if l=="EN" else f"{BASE_URL}/{l.lower()}/"
def rel(l, cur):   # релативна врска од тековната страница до јазикот l
    if cur=="EN": return "./" if l=="EN" else f"{l.lower()}/"
    return "../" if l=="EN" else f"../{l.lower()}/"

def plain(s): 
    import re; return html.unescape(re.sub(r"<[^>]+>","",s))
def a(s): return html.escape(plain(s), quote=True)

def page(lang):
    t = T[lang]; low = lang.lower()
    desc = a(t["heroSubtitle"])
    hreflangs = "\n".join(f'  <link rel="alternate" hreflang="{l.lower()}" href="{url(l)}">' for l in LANGS)
    hreflangs += f'\n  <link rel="alternate" hreflang="x-default" href="{url("EN")}">'
    og_alt = "\n".join(f'  <meta property="og:locale:alternate" content="{LOCALE[l]}">' for l in LANGS if l!=lang)
    bar = '\n        <span class="text-gray-300">/</span>\n'.join(
        f'        <a href="{rel(l,lang)}" hreflang="{l.lower()}" lang="{l.lower()}" title="{a(T[l]["pageTitle"])}" '
        f'class="hover:text-green-600 transition uppercase {"text-green-600 font-bold underline" if l==lang else ""}"'
        f'{" aria-current=\"page\"" if l==lang else ""}>{l}</a>' for l in LANGS)
    jsonld = json.dumps({
        "@context":"https://schema.org","@type":"WebSite","name":"NutrientsDB",
        "url":url(lang),"inLanguage":low,"description":plain(t["heroSubtitle"]),
        "potentialAction":{"@type":"SearchAction","target":f"{url(lang)}?q={{search_term_string}}","query-input":"required name=search_term_string"}
    }, ensure_ascii=False)
    msg_empty, msg_searching = S[lang]
    return f'''<!DOCTYPE html>
<html lang="{low}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{a(t["pageTitle"])}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url(lang)}">
{hreflangs}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="NutrientsDB">
  <meta property="og:title" content="{a(t["pageTitle"])}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url(lang)}">
  <meta property="og:locale" content="{LOCALE[lang]}">
{og_alt}
  <meta name="twitter:card" content="summary">
  <script type="application/ld+json">{jsonld}</script>
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
</head>
<body class="bg-gray-50 text-gray-800 font-sans antialiased">

  <header class="bg-white border-b border-gray-200 sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 py-4 flex flex-wrap justify-between items-center gap-4">
      <a href="{rel(lang,lang)}" class="flex items-center space-x-2">
        <i class="fa-solid fa-leaf text-green-600 text-2xl"></i>
        <span class="text-xl font-bold tracking-tight text-gray-900">Nutrients<span class="text-green-600">DB</span>.com</span>
      </a>

      <nav class="hidden md:flex space-x-6 text-sm font-medium text-gray-600">
        <a href="#search" class="hover:text-green-600 transition">{t["navSearch"]}</a>
        <a href="#features" class="hover:text-green-600 transition">{t["navFeatures"]}</a>
        <a href="#api" class="hover:text-green-600 transition">{t["navApi"]}</a>
      </nav>

      <a href="#contact" class="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition text-sm font-semibold">{t["navContactBtn"]}</a>
    </div>

    <!-- Јазични табови: вистински врски до посебни страници (индексирачки за пребарувачи) -->
    <div class="bg-gray-100 py-2 border-t border-gray-200 text-xs font-semibold tracking-wider text-gray-600">
      <nav aria-label="Languages" class="max-w-7xl mx-auto px-4 flex flex-wrap items-center justify-end gap-x-2 gap-y-1">
{bar}
      </nav>
    </div>
  </header>

  <main>
  <section class="max-w-5xl mx-auto px-4 py-16 text-center">
    <h1 class="text-4xl md:text-6xl font-extrabold text-gray-900 leading-tight mb-6">{t["heroTitle"]}</h1>
    <p class="text-lg md:text-xl text-gray-600 mb-8 max-w-2xl mx-auto">{t["heroSubtitle"]}</p>

    <div id="search" class="max-w-2xl mx-auto bg-white p-3 rounded-2xl shadow-lg border border-gray-100 flex flex-col md:flex-row gap-3">
      <input type="text" id="searchInput" aria-label="{a(t["searchBtnText"])}" placeholder="{a(t["searchPlaceholder"])}" class="flex-grow px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-green-500 text-gray-700">
      <button type="button" id="searchBtn" class="bg-green-600 text-white px-6 py-3 rounded-xl hover:bg-green-700 transition font-semibold flex items-center justify-center space-x-2">
        <i class="fa-solid fa-magnifying-glass"></i>
        <span>{t["searchBtnText"]}</span>
      </button>
    </div>
    <div id="searchResults" class="mt-6 text-left max-w-2xl mx-auto" aria-live="polite"></div>
  </section>

  <section id="features" class="bg-white py-16 border-t border-gray-100">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl font-bold text-center text-gray-900 mb-12">{t["featuresHeader"]}</h2>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="p-6 bg-gray-50 rounded-2xl border border-gray-100">
          <div class="w-12 h-12 bg-green-100 text-green-600 rounded-xl flex items-center justify-center text-xl mb-4"><i class="fa-solid fa-database"></i></div>
          <h3 class="text-xl font-bold mb-2">{t["f1Title"]}</h3>
          <p class="text-gray-600 text-sm">{t["f1Desc"]}</p>
        </div>
        <div id="api" class="p-6 bg-gray-50 rounded-2xl border border-gray-100">
          <div class="w-12 h-12 bg-green-100 text-green-600 rounded-xl flex items-center justify-center text-xl mb-4"><i class="fa-solid fa-bolt"></i></div>
          <h3 class="text-xl font-bold mb-2">{t["f2Title"]}</h3>
          <p class="text-gray-600 text-sm">{t["f2Desc"]}</p>
        </div>
        <div class="p-6 bg-gray-50 rounded-2xl border border-gray-100">
          <div class="w-12 h-12 bg-green-100 text-green-600 rounded-xl flex items-center justify-center text-xl mb-4"><i class="fa-solid fa-chart-pie"></i></div>
          <h3 class="text-xl font-bold mb-2">{t["f3Title"]}</h3>
          <p class="text-gray-600 text-sm">{t["f3Desc"]}</p>
        </div>
      </div>
    </div>
  </section>

  <section id="contact" class="py-16 max-w-4xl mx-auto px-4 text-center">
    <h2 class="text-3xl font-bold text-gray-900 mb-4">{t["contactTitle"]}</h2>
    <p class="text-gray-600 mb-8">{t["contactSubtitle"]}</p>
    <div class="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 max-w-lg mx-auto">
      <input type="email" id="contactEmail" aria-label="{a(t["emailPlaceholder"])}" placeholder="{a(t["emailPlaceholder"])}" class="w-full px-4 py-3 mb-4 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-green-500">
      <textarea id="contactMessage" aria-label="{a(t["msgPlaceholder"])}" placeholder="{a(t["msgPlaceholder"])}" rows="4" class="w-full px-4 py-3 mb-4 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-green-500"></textarea>
      <button type="button" class="w-full bg-green-600 text-white py-3 rounded-xl hover:bg-green-700 transition font-semibold">{t["contactBtn"]}</button>
    </div>
  </section>
  </main>

  <footer class="bg-gray-900 text-gray-400 py-8 border-t border-gray-800">
    <div class="max-w-6xl mx-auto px-4 text-center"><p class="text-sm">{t["footerText"]}</p></div>
  </footer>

  <script>
    var MSG_EMPTY = {json.dumps(msg_empty, ensure_ascii=False)};
    var MSG_SEARCHING = {json.dumps(msg_searching, ensure_ascii=False)};
    function esc(s) {{ return s.replace(/[&<>"']/g, function (c) {{ return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]; }}); }}
    function handleSearch() {{
      var q = document.getElementById('searchInput').value.trim();
      var out = document.getElementById('searchResults');
      if (!q) {{ out.innerHTML = '<p class="text-red-500 text-center">' + esc(MSG_EMPTY) + '</p>'; return; }}
      out.innerHTML = '<div class="p-4 bg-white rounded-xl shadow border border-gray-100"><p class="text-gray-600">' + esc(MSG_SEARCHING) + ': <strong>' + esc(q) + '</strong>...</p></div>';
    }}
    document.getElementById('searchBtn').addEventListener('click', handleSearch);
    document.getElementById('searchInput').addEventListener('keydown', function (e) {{ if (e.key === 'Enter') handleSearch(); }});
  </script>
</body>
</html>
'''

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
for l in LANGS:
    d = OUT if l=="EN" else OUT/l.lower()
    d.mkdir(exist_ok=True)
    (d/"index.html").write_text(page(l), encoding="utf-8")

today = datetime.date.today().isoformat()
links = lambda: "\n".join(f'    <xhtml:link rel="alternate" hreflang="{x.lower()}" href="{url(x)}"/>' for x in LANGS) + \
                f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url("EN")}"/>'
(OUT/"sitemap.xml").write_text(
 '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
 "\n".join(f'  <url>\n    <loc>{url(l)}</loc>\n    <lastmod>{today}</lastmod>\n{links()}\n  </url>' for l in LANGS) + "\n</urlset>\n", encoding="utf-8")
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n")
if CUSTOM_DOMAIN: (OUT/"CNAME").write_text(BASE_URL.replace("https://","").replace("http://","")+"\n")
(OUT/".nojekyll").write_text("")
(OUT/"404.html").write_text('<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>404</title></head><body style="font-family:sans-serif;text-align:center;padding:4rem"><h1>404</h1><p><a href="'+BASE_URL+'/">NutrientsDB.com</a></p></body></html>\n')
print("OK:", sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file()))
