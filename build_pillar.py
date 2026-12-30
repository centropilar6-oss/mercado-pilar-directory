#!/usr/bin/env python3
"""Build the static pillar page (guia.html) from viveros_pr.csv.

Frey structure: one long page, H2 per municipio (city clusters), intro copy with
target keywords, jump nav, ad slots, affiliate block, internal link grid, JSON-LD.
"""
import csv, html, json, os, re, unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "..", "viveros_pr.csv")

rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
rows = [r for r in rows if r["name"].strip()]
rows.sort(key=lambda r: ((r["municipio"] or "zz"), r["name"].lower()))


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def esc(s):
    return html.escape(s or "", quote=True)


def digits(s):
    return re.sub(r"\D", "", s or "")


by_muni = defaultdict(list)
for r in rows:
    by_muni[(r["municipio"] or "Sin municipio")].append(r)
munis = sorted(by_muni, key=lambda m: m.lower())

total = len(rows)
with_phone = sum(1 for r in rows if r["phone"])

# ---------- JSON-LD ----------
ld = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    "name": "Viveros en Puerto Rico",
    "numberOfItems": total,
    "itemListElement": [
        {
            "@type": "ListItem",
            "position": i,
            "item": {
                "@type": "GardenStore",
                "name": r["name"],
                "telephone": r["phone"] or None,
                "address": {"@type": "PostalAddress", "streetAddress": r["address"] or None,
                            "addressLocality": r["municipio"] or None,
                            "addressRegion": "PR", "addressCountry": "US"},
            },
        }
        for i, r in enumerate(rows, 1)
    ],
}
ld = {k: v for k, v in ld.items() if v is not None}

# ---------- sections ----------
sections = []
for m in munis:
    items = by_muni[m]
    blocks = []
    for r in items:
        tel = r["phone"]
        cats = [c.strip() for c in (r["categories"] or "").split(",") if c.strip()]
        blocks.append(f"""
      <article class="entry" id="{slug(r['name'])}">
        <h3>{esc(r['name'])}</h3>
        {'<p class="e-addr">' + esc(r['address']) + '</p>' if r['address'] else ''}
        {'<p class="e-hours">' + esc(r['hours']) + '</p>' if r['hours'] else ''}
        {'<p class="e-cats">' + ' · '.join(esc(c) for c in cats) + '</p>' if cats else ''}
        {'<p class="e-tel"><a href="tel:' + digits(tel) + '">' + esc(tel) + '</a></p>'
         if tel else '<p class="e-tel muted">sin teléfono</p>'}
        {'<p class="e-ig"><a href="' + esc(r['instagram']) + '" rel="noopener nofollow" target="_blank">Instagram</a></p>' if r['instagram'] else ''}
      </article>""")
    sections.append(f"""
    <section class="muni" id="{slug(m)}">
      <h2>Viveros en {esc(m)} <span class="count">{len(items)}</span></h2>
      <div class="entries">{''.join(blocks)}
      </div>
    </section>""")

toc = "".join(
    f'<a href="#{slug(m)}">{esc(m)} <span>{len(by_muni[m])}</span></a>' for m in munis
)

page = f"""<!doctype html>
<html lang="es">
<head><meta name="google-site-verification" content="bApRNipAXgSPg_H5VEv505j48X-4tVIpkbAW5KZecy0" /><meta name="google-site-verification" content="bApRNipAXgSPg_H5VEv505j48X-4tVIpkbAW5KZecy0" />
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Viveros en Puerto Rico — guía completa por municipio (2026)</title>
<meta name="description" content="Directorio de {total} viveros y garden centers en {len(munis)} municipios de Puerto Rico: teléfono, dirección, horario y tipo de plantas. Actualizado diciembre 2026.">
<link rel="canonical" href="https://centropilar6-oss.github.io/pilar-directories/pr/guia.html">
<link rel="stylesheet" href="assets/styles.css">
<style>
  .article {{ max-width: 860px; margin-inline: auto; }}
  .lede {{ font-size: 18px; line-height: 1.65; color: #33413a; }}
  .article h1 {{ font-family: Georgia, serif; font-size: clamp(28px, 4vw, 40px); line-height: 1.15; letter-spacing: -.02em; color: var(--charcoal); margin: 34px 0 14px; }}
  .article h2 {{ font-family: Georgia, serif; font-size: 24px; color: var(--charcoal); margin: 44px 0 6px; padding-bottom: 8px; border-bottom: 1px solid var(--line); scroll-margin-top: 80px; }}
  .count {{ font-family: -apple-system, sans-serif; font-size: 12px; color: var(--muted); border: 1px solid var(--line); border-radius: 20px; padding: 1px 8px; vertical-align: 3px; }}
  .entries {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; margin-top: 14px; }}
  .entry {{ background: var(--paper); border: 1px solid var(--line); border-radius: 12px; padding: 13px 15px; }}
  .entry h3 {{ margin: 0 0 4px; font-size: 15.5px; line-height: 1.3; }}
  .entry p {{ margin: 2px 0; font-size: 12.8px; color: var(--muted); }}
  .e-tel a {{ font-weight: 650; color: var(--crimson); font-size: 14px; }}
  .e-tel.muted {{ font-style: italic; }}
  .toc {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 22px 0 8px; }}
  .toc a {{ font-size: 12.5px; border: 1px solid var(--line); background: var(--paper); border-radius: 999px; padding: 4px 11px; color: var(--ink); }}
  .toc a span {{ color: var(--muted); }}
  .ad {{ margin: 26px 0; padding: 14px; border: 1px dashed #cfc6b1; border-radius: 10px; text-align: center; color: #8b7f68; font-size: 12px; letter-spacing: .08em; text-transform: uppercase; background: #fbf7ee; }}
  .aff {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin: 22px 0; }}
  .aff div {{ border: 1px solid var(--line); border-radius: 12px; padding: 14px 16px; background: var(--paper); }}
  .aff b {{ display: block; margin-bottom: 4px; }}
  .aff p {{ margin: 0; font-size: 13px; color: var(--muted); }}
  .note {{ font-size: 12.5px; color: var(--muted); border-left: 3px solid var(--orange); padding-left: 12px; margin: 26px 0; }}
  .links {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }}
</style>
</head>
<body>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="index.html" aria-label="Mercado Pilar, inicio">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="#f6f1e7" stroke-width="1.6" stroke-linecap="round">
          <path d="M6 21V5.5A2.5 2.5 0 0 1 8.5 3h4A2.5 2.5 0 0 1 15 5.5V21"/>
          <path d="M4 21h16M9 8h4M9 12h4M9 16h4"/>
        </svg>
      </span>
      <span><span class="brand-name">Mercado Pilar</span><span class="brand-tag">Viveros de Puerto Rico 🇵🇷</span></span>
    </a>
    <span class="header-spacer"></span>
    <div class="header-note"><a href="index.html">Ver el buscador →</a></div>
  </div>
</header>

<main class="wrap article">
  <h1>Viveros en Puerto Rico: guía completa por municipio</h1>
  <p class="lede">Dónde comprar plantas en Puerto Rico, pueblo por pueblo. Reunimos
  <strong>{total} viveros y garden centers</strong> en <strong>{len(munis)} municipios</strong> —con teléfono,
  dirección, horario y el tipo de plantas que cada uno trabaja— para que no tengas que abrir
  quince pestañas antes de salir de casa. Si buscas palmas, árboles frutales, ornamentales,
  orquídeas o suculentas, aquí está quién las tiene y a qué número llamar.</p>

  <div class="ad" data-ad-slot="pillar-top">espacio publicitario</div>

  <p class="lede">Cada ficha indica el municipio, la dirección cuando la conocemos y el teléfono
  directo. Los datos vienen de fuentes públicas y se actualizan por temporada; el horario puede
  cambiar en feriados, así que una llamada corta sigue siendo la mejor confirmación.</p>

  <nav class="toc" aria-label="Ir a un municipio">{toc}</nav>

  <div class="ad" data-ad-slot="pillar-mid">espacio publicitario</div>

  <div class="aff">
    <div><b>Herramientas de jardín</b><p>Palas, tijeras de podar y guantes para empezar el huerto o el jardín ornamental. <em>(enlace de afiliado)</em></p></div>
    <div><b>Riego y sustratos</b><p>Sistemas de goteo, mangueras y tierra preparada para plantas tropicales. <em>(enlace de afiliado)</em></p></div>
  </div>

  {''.join(sections)}

  <h2 id="como-elegir">Cómo elegir un vivero</h2>
  <p class="lede">Tres cosas separan un vivero que sirve de uno que decepciona: que las plantas
  estén aclimatadas al sol y la humedad de tu zona, que tengan stock constante (no solo en
  temporada de siembra) y que el personal sepa responderte por teléfono antes de que manejes
  cuarenta minutos. Por eso cada ficha incluye el número: llama, pregunta si tienen lo que
  buscas y si el horario de hoy se mantiene.</p>

  <div class="ad" data-ad-slot="pillar-bottom">espacio publicitario</div>

  <p class="note">Datos recopilados el 24 de diciembre de 2026 a partir de búsquedas públicas en
  Google e Instagram. {with_phone} de {total} fichas tienen teléfono; ninguno ha sido confirmado
  directamente con el negocio. Si eres dueño de un vivero y quieres corregir o reclamar tu ficha,
  escríbenos y lo actualizamos.</p>

  <h2 id="municipios">Todos los municipios</h2>
  <div class="links toc">{toc}</div>
</main>

<footer class="site-foot">
  <div class="wrap foot-grid">
    <div><div class="foot-brand">Mercado Pilar</div><div style="margin-top:6px">Directorio de viveros de Puerto Rico</div></div>
    <div class="foot-small">© 2026 Mercado Pilar · <a href="index.html">Buscador</a> · <a href="patrocina.html">Patrocina tu vivero</a></div>
  </div>
</footer>

<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</body>
</html>
"""

out = os.path.join(HERE, "guia.html")
open(out, "w", encoding="utf-8").write(page)
print(f"guia.html {len(page.encode())/1024:.0f} KB | {total} fichas | {len(munis)} municipios | {with_phone} con teléfono")
