# -*- coding: utf-8 -*-
"""Erzeugt die komplette Website in allen Sprachen.
Aufruf:  python3 build.py
Inhalte werden aus content.py gelesen."""

import io, os, shutil
from content import SITE, LANGS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAGES = ["index", "winter", "sommer", "ausstattung", "preise", "anfahrt", "buchen"]
NAVKEY = {"index": "nav_start", "winter": "nav_winter", "sommer": "nav_sommer",
          "ausstattung": "nav_ausstattung", "preise": "nav_preise",
          "anfahrt": "nav_anfahrt", "buchen": "nav_buchen"}
ORDER = ["de", "en", "fr", "sl", "it", "nl"]


def outdir(lang):
    return ROOT if lang == "de" else os.path.join(ROOT, lang)


def prefix(lang):
    return "" if lang == "de" else "../"


def url(lang, page):
    tail = "" if page == "index" else page + ".html"
    if lang == "de":
        return SITE["base_url"] + "/" + tail
    return SITE["base_url"] + "/" + lang + "/" + tail


def head(lang, page, t):
    p = prefix(lang)
    title = t[{"index": "t_title", "winter": "w_title", "sommer": "s_title",
               "ausstattung": "a_title", "preise": "p_title",
               "anfahrt": "an_title", "buchen": "b_title"}[page]]
    desc = t[{"index": "t_desc", "winter": "w_desc", "sommer": "s_desc",
              "ausstattung": "a_desc", "preise": "p_desc",
              "anfahrt": "an_desc", "buchen": "b_desc"}[page]]
    alts = "\n".join(
        '<link rel="alternate" hreflang="%s" href="%s">' % (l, url(l, page)) for l in ORDER)
    alts += '\n<link rel="alternate" hreflang="x-default" href="%s">' % url("de", page)
    return """<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
%s
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<meta property="og:image" content="%simages/hero-start.jpg">
<link rel="stylesheet" href="%scss/style.css">
</head>
<body>
""" % (lang, title, desc, url(lang, page), alts, title, desc,
       SITE["base_url"] + "/", p)


def jsonld(lang, t):
    """Strukturierte Daten fuer Google (schema.org LodgingBusiness)."""
    import json
    data = {
        "@context": "https://schema.org",
        "@type": "LodgingBusiness",
        "name": SITE["name"],
        "description": t["t_desc"],
        "url": url(lang, "index"),
        "image": SITE["base_url"] + "/images/hero-start.jpg",
        "telephone": SITE["phone_display"],
        "email": SITE["email"],
        "priceRange": SITE["price"] + " EUR",
        "petsAllowed": True,
        "numberOfRooms": int(SITE["bedrooms"]),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE["street"],
            "postalCode": SITE["zip"],
            "addressLocality": SITE["city"],
            "addressRegion": "Kärnten",
            "addressCountry": "AT",
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": SITE["lat"],
            "longitude": SITE["lon"],
        },
        "amenityFeature": [
            {"@type": "LocationFeatureSpecification", "name": t["am%d" % i], "value": True}
            for i in range(1, 13)
        ],
        "makesOffer": {
            "@type": "Offer",
            "price": SITE["price"],
            "priceCurrency": "EUR",
            "description": t["p_sub"],
        },
    }
    return ('<script type="application/ld+json">\n'
            + json.dumps(data, ensure_ascii=False, indent=2)
            + "\n</script>\n")


def nav(lang, page, t):
    p = prefix(lang)
    items = ""
    for pg in PAGES:
        href = p + "index.html" if (pg == "index" and lang == "de") else None
        href = ("index.html" if pg == "index" else pg + ".html")
        cls = ' class="active"' if pg == page else ""
        items += '        <a href="%s"%s>%s</a>\n' % (href, cls, t[NAVKEY[pg]])
    opts = ""
    for l in ORDER:
        tail = "index.html" if page == "index" else page + ".html"
        target = ("../" + tail) if (l == "de" and lang != "de") else \
                 (tail if l == lang else
                  (l + "/" + tail if lang == "de" else "../" + l + "/" + tail))
        sel = " selected" if l == lang else ""
        opts += '          <option value="%s"%s>%s</option>\n' % (target, sel, LANGS[l]["lang_name"])
    return """<header class="nav">
  <div class="nav-inner">
    <a href="%sindex.html" class="nav-logo">%s</a>
    <nav class="nav-links">
%s    </nav>
    <div class="nav-right">
      <select class="lang-select" aria-label="Sprache" onchange="location.href=this.value">
%s      </select>
      <button class="nav-toggle" aria-label="%s">&#9776;</button>
    </div>
  </div>
</header>
""" % ("", SITE["name"], items, opts, t["menu_label"])


def hero(lang, img, eyebrow, h1, sub, links="", compact=True):
    p = prefix(lang)
    cls = "hero hero-compact" if compact else "hero"
    eb = '    <span class="eyebrow">%s</span>\n' % eyebrow if eyebrow else ""
    return """<section class="%s" style="background-image:url('%simages/%s');">
  <div class="hero-inner">
%s    <h1 class="headline-xl">%s</h1>
    <p class="subhead">%s</p>
%s  </div>
</section>
""" % (cls, p, img, eb, h1, sub, links)


def stats(items):
    cells = "".join(
        '      <div class="stat"><span class="value">%s</span><span class="label">%s</span></div>\n' % (v, l)
        for v, l in items)
    return '    <div class="stats">\n%s    </div>\n' % cells


def features(items, cls="feature-grid"):
    out = '    <div class="%s reveal">\n' % cls
    for glyph, h, txt in items:
        out += ('      <div class="feature"><span class="glyph">%s</span>'
                '<h3>%s</h3><p>%s</p></div>\n' % (glyph, h, txt))
    out += "    </div>\n"
    return out


def gallery(lang, imgs):
    p = prefix(lang)
    cells = "".join('      <img src="%simages/%s" alt="%s" loading="lazy">\n' % (p, i, SITE["name"])
                    for i in imgs)
    return '    <div class="gallery reveal">\n%s    </div>\n' % cells


def cta(lang, t, h, sub):
    return """<section class="section bg-black">
  <div class="wrap-text center reveal">
    <h2 class="headline-lg">%s</h2>
    <p class="subhead" style="color:#a1a1a6;">%s</p>
    <p style="margin-top:28px;"><a href="buchen.html" class="btn btn-primary">%s</a></p>
  </div>
</section>
""" % (h, sub, t["cta_btn"])


def footer(lang, t):
    p = prefix(lang)
    legal = p  # Rechtstexte liegen nur auf Deutsch im Hauptverzeichnis
    return """<footer class="footer">
  <div class="wrap">
    <div class="footer-cols">
      <div>
        <h4>%s</h4>
        <ul>
          <li><a href="winter.html">%s</a></li>
          <li><a href="sommer.html">%s</a></li>
          <li><a href="ausstattung.html">%s</a></li>
        </ul>
      </div>
      <div>
        <h4>%s</h4>
        <ul>
          <li><a href="preise.html">%s</a></li>
          <li><a href="buchen.html">%s</a></li>
          <li><a href="anfahrt.html">%s</a></li>
        </ul>
      </div>
      <div>
        <h4>%s</h4>
        <p>%s<br>%s %s<br>%s</p>
        <p><a href="tel:%s">%s</a><br><a href="mailto:%s">%s</a></p>
      </div>
    </div>
    <div class="footer-bottom">
      <span>Copyright &copy; 2026 %s. %s</span>
      <span><a href="%simpressum.html">%s</a> &nbsp;|&nbsp; <a href="%sdatenschutz.html">%s</a></span>
    </div>
  </div>
</footer>

<script src="%sjs/main.js"></script>
</body>
</html>
""" % (t["foot_stay"], t["nav_winter"], t["nav_sommer"], t["nav_ausstattung"],
       t["foot_book"], t["nav_preise"], t["nav_buchen"], t["nav_anfahrt"],
       t["foot_contact"], SITE["street"], SITE["zip"], SITE["city"], "Österreich",
       SITE["phone_link"], SITE["phone_display"], SITE["email"], SITE["email"],
       SITE["name"], t["foot_rights"], legal, t["foot_impressum"], legal,
       t["foot_datenschutz"], p)


# ---------------------------------------------------------------- Seiten

def page_index(lang, t):
    links = ('    <div class="link-row">\n'
             '      <a href="buchen.html" class="link-chevron">%s</a>\n'
             '      <a href="ausstattung.html" class="link-chevron">%s</a>\n'
             '    </div>\n' % (t["hero_l1"], t["hero_l2"]))
    p = prefix(lang)
    html = head(lang, "index", t) + jsonld(lang, t) + nav(lang, "index", t)
    html += hero(lang, "hero-start.jpg", "", SITE["name"], t["hero_sub"], links, compact=False)
    html += """<section class="section">
  <div class="wrap-text center reveal">
    <span class="eyebrow">%s</span>
    <h2 class="headline-lg">%s</h2>
    <p class="subhead">%s</p>
  </div>
</section>

<section class="section-tight bg-surface">
  <div class="wrap reveal">
%s  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <div class="tiles reveal">
      <article class="tile" style="background-image:url('%simages/hero-winter.jpg');">
        <div class="tile-content">
          <h3>%s</h3><p>%s</p>
          <a href="winter.html" class="link-chevron" style="color:#fff;">%s</a>
        </div>
      </article>
      <article class="tile" style="background-image:url('%simages/hero-sommer.jpg');">
        <div class="tile-content">
          <h3>%s</h3><p>%s</p>
          <a href="sommer.html" class="link-chevron" style="color:#fff;">%s</a>
        </div>
      </article>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:48px;">
      <h2 class="headline-md">%s</h2>
    </div>
%s  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:44px;">
      <h2 class="headline-md">%s</h2>
      <p class="body-text">%s</p>
    </div>
%s  </div>
</section>

""" % (t["i_eyebrow"], t["i_h"], t["i_p"],
       stats([(t["s1v"], t["s1l"]), (t["s2v"], t["s2l"]),
              (t["s3v"], t["s3l"]), (t["s4v"], t["s4l"])]),
       p, t["tw_h"], t["tw_p"], t["tile_link"],
       p, t["ts_h"], t["ts_p"], t["tile_link"],
       t["aud_h"],
       features([("\U0001F46A", t["aud1_h"], t["aud1_p"]),
                 ("\U0001F942", t["aud2_h"], t["aud2_p"]),
                 ("\U00002764", t["aud3_h"], t["aud3_p"])]),
       t["gal_h"], t["gal_p"],
       gallery(lang, ["galerie-1.jpg", "galerie-2.jpg", "galerie-3.jpg",
                      "galerie-4.jpg", "galerie-5.jpg", "galerie-6.jpg"]))
    html += cta(lang, t, t["cta_h"], t["cta_p"])
    html += footer(lang, t)
    return html


def page_winter(lang, t):
    p = prefix(lang)
    html = head(lang, "winter", t) + nav(lang, "winter", t)
    html += hero(lang, "hero-winter.jpg", t["w_eyebrow"], t["w_h1"], t["w_sub"])
    html += """<section class="section">
  <div class="wrap-text center reveal">
    <h2 class="headline-lg">%s</h2>
    <p class="subhead">%s</p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <div class="tiles reveal">
      <article class="tile" style="background-image:url('%simages/galerie-4.jpg'); min-height:480px;">
        <div class="tile-content"><h3>%s</h3><p>%s</p></div>
      </article>
      <article class="tile" style="background-image:url('%simages/galerie-1.jpg'); min-height:480px;">
        <div class="tile-content"><h3>%s</h3><p>%s</p></div>
      </article>
    </div>
  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
%s  </div>
</section>

""" % (t["w_h2"], t["w_p"], p, t["wf1_h"], t["wf1_p"], p, t["wf4_h"], t["wf4_p"],
       features([("⛷", t["wf1_h"], t["wf1_p"]),
                 ("\U0001F3BF", t["wf2_h"], t["wf2_p"]),
                 ("\U0001F6D2", t["wf3_h"], t["wf3_p"]),
                 ("\U0001F3C2", t["wf4_h"], t["wf4_p"]),
                 ("\U0001F9E4", t["wf5_h"], t["wf5_p"]),
                 ("\U0001F525", t["wf6_h"], t["wf6_p"])]))
    html += cta(lang, t, t["cta_h"], t["cta_p"])
    html += footer(lang, t)
    return html


def page_sommer(lang, t):
    p = prefix(lang)
    html = head(lang, "sommer", t) + nav(lang, "sommer", t)
    html += hero(lang, "hero-sommer.jpg", t["s_eyebrow"], t["s_h1"], t["s_sub"])
    html += """<section class="section">
  <div class="wrap-text center reveal">
    <h2 class="headline-lg">%s</h2>
    <p class="subhead">%s</p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <div class="tiles tiles-1 reveal">
      <article class="tile" style="background-image:url('%simages/galerie-2.jpg'); min-height:520px;">
        <div class="tile-content" style="max-width:620px;"><h3>%s</h3><p>%s</p></div>
      </article>
    </div>
  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
%s  </div>
</section>

""" % (t["s_h2"], t["s_p"], p, t["sf2_h"], t["sf2_p"],
       features([("\U0001F97E", t["sf1_h"], t["sf1_p"]),
                 ("⛰", t["sf2_h"], t["sf2_p"]),
                 ("\U0001F6B5", t["sf3_h"], t["sf3_p"]),
                 ("\U0001F356", t["sf4_h"], t["sf4_p"]),
                 ("\U0001F42E", t["sf5_h"], t["sf5_p"]),
                 ("\U0001F33F", t["sf6_h"], t["sf6_p"])]))
    html += cta(lang, t, t["cta_h"], t["cta_p"])
    html += footer(lang, t)
    return html


def page_ausstattung(lang, t):
    ams = "".join("      <li>%s</li>\n" % t["am%d" % i] for i in range(1, 13))
    html = head(lang, "ausstattung", t) + nav(lang, "ausstattung", t)
    html += hero(lang, "hero-ausstattung.jpg", t["a_eyebrow"], t["a_h1"], t["a_sub"])
    html += """<section class="section">
  <div class="wrap center reveal">
    <h2 class="headline-md">%s</h2>
    <div style="height:36px;"></div>
%s  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
    <div class="feature-grid feature-grid-2 reveal">
      <div class="feature"><span class="glyph">\U0001F6CF</span><h3>%s</h3><p>%s</p></div>
      <div class="feature"><span class="glyph">\U0001F6BF</span><h3>%s</h3><p>%s</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:40px;">
      <h2 class="headline-md">%s</h2>
    </div>
    <ul class="amenities reveal">
%s    </ul>
  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
%s  </div>
</section>

""" % (t["a_stats_h"],
       stats([(t["a_s1v"], t["a_s1l"]), (t["a_s2v"], t["a_s2l"]),
              (t["a_s3v"], t["a_s3l"]), (t["a_s4v"], t["a_s4l"])]),
       t["a_sleep_h"], t["a_sleep_p"], t["a_bath_h"], t["a_bath_p"],
       t["a_h2"], ams,
       gallery(lang, ["galerie-3.jpg", "galerie-5.jpg", "galerie-6.jpg"]))
    html += cta(lang, t, t["cta_h"], t["cta_p"])
    html += footer(lang, t)
    return html


def page_preise(lang, t):
    rows = "".join(
        "        <tr><td>%s</td><td>%s</td></tr>\n" % (t["p_r%dl" % i], t["p_r%dv" % i])
        for i in range(1, 7))
    html = head(lang, "preise", t) + nav(lang, "preise", t)
    html += hero(lang, "hero-preise.jpg", t["p_eyebrow"], t["p_h1"], t["p_sub"])
    html += """<section class="section">
  <div class="wrap-text center reveal">
    <div class="price-lead">
      <span class="amount">%s &euro;</span>
      <span class="per">/ %s</span>
    </div>
    <p class="body-text">%s</p>
  </div>
</section>

<section class="section-tight">
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:32px;">
      <h2 class="headline-md">%s</h2>
    </div>
    <div class="table-card reveal">
      <table class="price-table">
        <thead><tr><th>%s</th><th>%s</th></tr></thead>
        <tbody>
%s        </tbody>
      </table>
    </div>
    <p class="note reveal" style="margin-top:20px;">%s</p>
    <p class="note reveal" style="margin-top:12px;">%s</p>
  </div>
</section>

<section class="section bg-surface">
  <div class="wrap-text center reveal">
    <h2 class="headline-md">%s</h2>
    <p class="subhead">%s</p>
  </div>
</section>

""" % (SITE["price"], t["s4l"], t["p_sub"], t["p_h2"], t["p_th1"], t["p_th2"],
       rows, t["p_note1"], t["p_note2"], t["p_ex_h"], t["p_ex_p"])
    html += cta(lang, t, t["cta_h"], t["cta_p"])
    html += footer(lang, t)
    return html


def page_anfahrt(lang, t):
    html = head(lang, "anfahrt", t) + nav(lang, "anfahrt", t)
    html += hero(lang, "hero-anfahrt.jpg", t["an_eyebrow"], t["an_h1"], t["an_sub"])
    html += """<section class="section">
  <div class="wrap">
    <div class="split reveal">
      <div class="contact-card">
        <h2 class="headline-sm">%s</h2>
        <dl>
          <dt>%s</dt><dd>%s<br>%s<br>%s %s<br>Österreich</dd>
          <dt>Telefon</dt><dd><a href="tel:%s">%s</a></dd>
          <dt>E-Mail</dt><dd><a href="mailto:%s">%s</a></dd>
        </dl>
        <p style="margin-top:26px;"><a href="buchen.html" class="btn btn-primary">%s</a></p>
      </div>
      <div class="map-consent" id="map-box">
        <p>%s</p>
        <button class="btn btn-primary" id="map-load" type="button">%s</button>
      </div>
    </div>
  </div>
</section>

<section class="section bg-surface">
  <div class="wrap">
%s  </div>
</section>

""" % (t["an_contact_h"], t["an_addr_h"], SITE["owner"], SITE["street"],
       SITE["zip"], SITE["city"], SITE["phone_link"], SITE["phone_display"],
       SITE["email"], SITE["email"], t["cta_btn"], t["map_note"], t["map_load"],
       features([("\U0001F697", t["anf1_h"], t["anf1_p"]),
                 ("\U0001F17F", t["anf2_h"], t["anf2_p"]),
                 ("❄", t["anf3_h"], t["anf3_p"])]))
    map_src = ("https://www.openstreetmap.org/export/embed.html"
               "?bbox=13.93%%2C46.80%%2C14.02%%2C46.86&amp;layer=mapnik&amp;marker=%s%%2C%s"
               ) % (SITE["lat"], SITE["lon"])
    map_js = (
        '<script>\n'
        '  (function () {\n'
        '    var b = document.getElementById("map-load");\n'
        '    if (!b) return;\n'
        '    b.addEventListener("click", function () {\n'
        '      var box = document.getElementById("map-box");\n'
        '      box.classList.remove("map-consent");\n'
        '      box.classList.add("map-frame");\n'
        '      box.innerHTML = \'<iframe title="Karte" loading="lazy" src="' + map_src + '"></iframe>\';\n'
        '    });\n'
        '  })();\n'
        '</script>\n</body>')
    html += footer(lang, t).replace("</body>", map_js)
    return html


def page_buchen(lang, t):
    steps = ""
    for i in range(1, 5):
        steps += ('      <div class="feature"><span class="glyph">%d</span>'
                  '<h3>%s</h3><p>%s</p></div>\n' % (i, t["b_st%d_h" % i], t["b_st%d_p" % i]))
    html = head(lang, "buchen", t) + nav(lang, "buchen", t)
    html += hero(lang, "hero-buchen.jpg", t["b_eyebrow"], t["b_h1"], t["b_sub"])
    html += """<section class="section bg-surface">
  <div class="wrap">
    <div class="split reveal">
      <form class="form-card" id="booking-form">
        <h2 class="headline-sm">%s</h2>
        <div class="field-row">
          <div><label for="anreise">%s</label><input type="date" id="anreise" name="anreise" required></div>
          <div><label for="abreise">%s</label><input type="date" id="abreise" name="abreise" required></div>
        </div>
        <div class="field-row">
          <div><label for="personen">%s</label><input type="number" id="personen" name="personen" min="1" max="7" value="2" required></div>
          <div><label for="haustier">%s</label>
            <select id="haustier" name="haustier">
              <option value="%s">%s</option>
              <option value="%s">%s</option>
            </select>
          </div>
        </div>
        <label for="name">%s</label>
        <input type="text" id="name" name="name" required>
        <div class="field-row">
          <div><label for="email">%s</label><input type="email" id="email" name="email" required></div>
          <div><label for="telefon">%s</label><input type="tel" id="telefon" name="telefon"></div>
        </div>
        <label for="nachricht">%s</label>
        <textarea id="nachricht" name="nachricht" placeholder="%s"></textarea>
        <p style="margin-top:26px;"><button type="submit" class="btn btn-primary" style="width:100%%;">%s</button></p>
        <p class="footnote">%s</p>
      </form>

      <div>
        <h2 class="headline-md">%s</h2>
        <div class="feature-grid feature-grid-2" style="margin-top:28px;">
%s        </div>
        <div class="contact-card" style="margin-top:24px;">
          <h3 class="headline-sm">%s</h3>
          <dl>
            <dt>Telefon</dt><dd><a href="tel:%s">%s</a></dd>
            <dt>E-Mail</dt><dd><a href="mailto:%s">%s</a></dd>
          </dl>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap-text">
    <div class="widget-slot" id="booking-widget">%s</div>
  </div>
</section>

""" % (t["b_form_h"], t["b_from"], t["b_to"], t["b_guests"], t["b_pets"],
       t["b_no"], t["b_no"], t["b_yes"], t["b_yes"],
       t["b_name"], t["b_email"], t["b_phone"], t["b_msg"], t["b_msg_ph"],
       t["b_submit"], t["b_note"], t["b_steps_h"], steps, t["b_direct_h"],
       SITE["phone_link"], SITE["phone_display"], SITE["email"], SITE["email"],
       t["b_widget_note"])
    script = """<script>
  document.getElementById("booking-form").addEventListener("submit", function (e) {
    e.preventDefault();
    var f = e.target;
    var body =
      "%s: " + f.anreise.value + "\\n" +
      "%s: " + f.abreise.value + "\\n" +
      "%s: " + f.personen.value + "\\n" +
      "%s: " + f.haustier.value + "\\n" +
      "%s: " + f.name.value + "\\n" +
      "%s: " + f.email.value + "\\n" +
      "%s: " + f.telefon.value + "\\n\\n" + f.nachricht.value;
    window.location.href = "mailto:%s?subject=" +
      encodeURIComponent("%s") + "&body=" + encodeURIComponent(body);
  });
</script>
</body>""" % (t["b_from"], t["b_to"], t["b_guests"], t["b_pets"], t["b_name"],
              t["b_email"], t["b_phone"], SITE["email"], t["b_mail_subject"])
    html += footer(lang, t).replace("</body>", script)
    return html


BUILDERS = {"index": page_index, "winter": page_winter, "sommer": page_sommer,
            "ausstattung": page_ausstattung, "preise": page_preise,
            "anfahrt": page_anfahrt, "buchen": page_buchen}


def write(path, text):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, "w", encoding="utf-8").write(text)


def main():
    n = 0
    for lang, t in LANGS.items():
        for pg in PAGES:
            write(os.path.join(outdir(lang), pg + ".html"), BUILDERS[pg](lang, t))
            n += 1
    # Sitemap
    urls = ""
    for lang in ORDER:
        for pg in PAGES:
            urls += "  <url><loc>%s</loc></url>\n" % url(lang, pg)
    write(os.path.join(ROOT, "sitemap.xml"),
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + urls + "</urlset>\n")
    write(os.path.join(ROOT, "robots.txt"),
          "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE["base_url"])
    print("%d Seiten erzeugt, Sitemap und robots.txt geschrieben." % n)


if __name__ == "__main__":
    main()
