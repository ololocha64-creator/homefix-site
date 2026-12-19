"""Генерує картки послуг, вікна з цінами, меню та JSON-LD з prices.json у index.html.

Запуск:  python3 tools/build.py
Змінюйте ціни лише в prices.json — потім запустіть скрипт.
"""
import json
import pathlib
import re
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "prices.json").read_text(encoding="utf-8"))
cats = data["categories"]


def money(v):
    if v is None:
        return "за кошторисом"
    if v == 0:
        return "безкоштовно"
    return "від " + f"{v:,}".replace(",", " ") + " грн"


def unit(u, v):
    return "" if v in (None, 0) else f"/{u}"


ICONS = {
    "roller": '<rect x="3" y="3" width="14" height="6" rx="1.5"/><path d="M17 6h3v5h-8v3"/><rect x="10" y="14" width="4" height="7" rx="1"/>',
    "bolt": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "gate": '<path d="M3 21V4M21 21V4M3 8c3-2 6-3 9-3s6 1 9 3M3 13h18M8 7v14M12 5v16M16 7v14"/>',
    "fence": '<path d="M4 21V7l2-3 2 3v14M10 21V7l2-3 2 3v14M16 21V7l2-3 2 3v14M2 11h20M2 17h20"/>',
    "roof": '<path d="M2 12 12 4l10 8"/><path d="M5 10v10h14V10"/><path d="M16 7V4h2v4.5"/>',
    "layers": '<path d="M12 2 3 7l9 5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    "extension": '<path d="M3 21V11l6-5 6 5v10z"/><path d="M15 13h6v8h-6"/><path d="M18 6v5M15.5 8.5h5"/>',
    "tank": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
    "camera": '<path d="M3 7h12l3 3v3l-3 3H3z"/><path d="M8 16v5M5 21h6"/><circle cx="9" cy="11.5" r="1.5"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
    "truck": '<path d="M2 6h11v10H2zM13 9h5l3 3v4h-8"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    "box": '<path d="m3 7 9-4 9 4v10l-9 4-9-4z"/><path d="m3 7 9 4 9-4M12 11v10"/>',
}


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


cards = "\n".join(
    f'''    <a class="card" href="{c["slug"]}/" data-open="{c["id"]}">{icon(c["icon"])}<h3>{escape(c["name"])}</h3><p>{escape(c["text"])}</p><div class="card__foot"><b>{escape(c["from"])}</b><span class="more">Усі ціни →</span></div></a>'''
    for c in cats
)

faq_html = "\n".join(f'    <details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q, a in data["faq"])
faq_ld = '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in data["faq"]]},
    ensure_ascii=False, indent=2) + "\n</script>"

# Приклад кошторису — рахується з prices.json
lookup = {(c["id"], n): (u, v) for c in cats for n, u, v in c["items"]}
ex_rows, ex_total = [], 0
for cid, n, qty in data["example"]["items"]:
    u, v = lookup[(cid, n)]
    s_ = v * qty
    ex_total += s_
    ex_rows.append(f'        <tr><td>{escape(n)}</td><td>{qty} {escape(u)}</td><td>{s_:,} грн</td></tr>'.replace(",", " "))
fmt = lambda x: f"{x:,}".replace(",", " ")
estimate = f'''    <div class="estimate__doc">
      <div class="estimate__head"><span>Кошторис · приклад</span><b>{escape(data["example"]["title"])}</b></div>
      <table>
        <thead><tr><th>Робота</th><th>К-сть</th><th>Сума</th></tr></thead>
        <tbody>
{chr(10).join(ex_rows)}
        </tbody>
      </table>
      <div class="estimate__total"><span>Разом за роботу</span><b>{fmt(ex_total)} грн</b></div>
      <p class="estimate__note">Приклад розрахунку за нашим прайсом, без матеріалів. Ваша сума — після заміру.</p>
    </div>'''

# Галерея з\'являється сама, коли в img/works/ є фото
works_dir = ROOT / "img" / "works"
photos = sorted(p_ for p_ in works_dir.glob("*") if p_.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")) if works_dir.exists() else []
works = ""
if photos:
    figs = "\n".join(
        f'      <figure><img src="img/works/{ph.name}" alt="{escape(ph.stem.replace("-", " ").replace("_", " "))}" loading="lazy"></figure>'
        for ph in photos)
    works = f'''<section id="works" class="wrap sec">
  <p class="eyebrow eyebrow--dark">Роботи</p>
  <h2>Наші об\'єкти</h2>
  <div class="gallery">
{figs}
  </div>
</section>'''

dialogs = []
for c in cats:
    rows = "\n".join(
        f'          <tr><td>{escape(n)}</td><td>{escape(money(v))}{escape(unit(u, v))}</td></tr>'
        for n, u, v in c["items"]
    )
    dialogs.append(f'''<dialog class="price" id="{c["id"]}" aria-labelledby="{c["id"]}-t">
  <div class="price__in">
    <button class="price__x" type="button" data-close aria-label="Закрити">×</button>
    <h2 id="{c["id"]}-t">{escape(c["name"])}</h2>
    <p class="price__note">{escape(data["note"])}</p>
    <table>
      <thead><tr><th>Робота</th><th>Ціна</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table>
    <div class="btns"><a class="btn" href="https://t.me/GringoCook0LD">Замовити в Telegram</a><a class="btn btn--line" href="tel:+380739885542">+38 073 988 55 42</a></div>
    <p class="price__page"><a href="{c["slug"]}/">Сторінка послуги «{escape(c["name"])}» →</a></p>
  </div>
</dialog>''')

offers = []
for c in cats:
    for n, u, v in c["items"]:
        o = {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "category": c["name"]}}
        if v:
            o["priceSpecification"] = {"@type": "UnitPriceSpecification", "minPrice": v, "priceCurrency": "UAH", "unitText": u}
        offers.append(o)
business = data["business"]
business = {"@context": "https://schema.org", **business,
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Послуги та ціни HomeFix", "itemListElement": offers}}
business_ld = '<script type="application/ld+json">\n' + json.dumps(business, ensure_ascii=False, indent=2) + "\n</script>"


def put(html, name, content):
    pat = re.compile(rf"(<!-- {name}:start -->)(.*?)(<!-- {name}:end -->)", re.S)
    assert pat.search(html), name
    return pat.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), html)


p = ROOT / "index.html"
html = p.read_text(encoding="utf-8")
html = put(html, "faq", faq_html)
html = put(html, "faqld", faq_ld)
html = put(html, "estimate", estimate)
html = put(html, "works", works)
html = put(html, "cards", cards)
html = put(html, "dialogs", "\n".join(dialogs))
html = put(html, "business", business_ld)
p.write_text(html, encoding="utf-8")
print(f"OK: {len(cats)} категорій, {len(offers)} позицій")

# ---------- Сторінки послуг, sitemap.xml, llms.txt ----------
import datetime

SITE = data["site"].rstrip("/") + "/"
TODAY = datetime.date.today().isoformat()
PHONE, PHONE_TXT, TG = "+380739885542", "+38 073 988 55 42", "https://t.me/GringoCook0LD"
FAQ_COMMON = [
    ("Скільки коштує виклик майстра?", "Виїзд на замір і кошторис — 500 грн. Якщо замовляєте роботи, ця сума зараховується в їхню вартість."),
    ("Де ви працюєте?", "Усі райони Кривого Рогу та найближчі села й селища."),
    ("Коли ви приїжджаєте?", "У будні — з 17:00, у суботу й неділю — з 8:00 до 20:00. Заявки приймаємо щодня."),
]


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"


def service_page(c):
    url = SITE + c["slug"] + "/"
    rows = "\n".join(
        f'        <tr><td>{escape(n)}</td><td>{escape(money(v))}{escape(unit(u, v))}</td></tr>'
        for n, u, v in c["items"]
    )
    faq = "\n".join(f'    <details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q, a in FAQ_COMMON)
    others = "\n".join(
        f'      <a href="../{o["slug"]}/">{escape(o["name"])}</a>' for o in cats if o["id"] != c["id"]
    )
    offers = [{"@type": "Offer", "name": n, "priceSpecification": {"@type": "UnitPriceSpecification", "minPrice": v,
               "priceCurrency": "UAH", "unitText": u}} for n, u, v in c["items"] if v]
    service_ld = {"@context": "https://schema.org", "@type": "Service", "name": c["h1"], "serviceType": c["name"],
                  "description": c["intro"], "url": url,
                  "provider": {"@type": "HomeAndConstructionBusiness", "name": "HomeFix", "url": SITE, "telephone": PHONE},
                  "areaServed": {"@type": "City", "name": "Кривий Ріг"}, "offers": offers}
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "HomeFix", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": c["name"], "item": url}]}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_COMMON]}
    desc = f'{c["intro"]} Ціни від HomeFix, Кривий Ріг. Телефон {PHONE_TXT}.'
    return f'''<!doctype html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(c["title"])} | HomeFix</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(c["title"])}">
<meta property="og:description" content="{escape(c["intro"])}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="uk_UA">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@500;600;700&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#121417">
{ld(service_ld)}
{ld(crumbs_ld)}
{ld(faq_ld)}
</head>
<body>
<header class="top">
  <div class="wrap top__in">
    <a href="../" class="logo" aria-label="HomeFix — на головну"><svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#B5632D"/><path d="M8 15.5 16 9l8 6.5M11 14v9h10v-9" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>HomeFix</span></a>
    <nav class="nav" aria-label="Головне меню"><a href="../#services">Усі послуги</a><a href="../#process">Як працюємо</a><a href="../#faq">Питання</a></nav>
    <a class="top__phone" href="tel:{PHONE}">{PHONE_TXT}</a>
  </div>
</header>
<main class="wrap sec page">
  <nav class="crumbs" aria-label="Навігація"><a href="../">Головна</a> / <span>{escape(c["name"])}</span></nav>
  <h1>{escape(c["h1"])}</h1>
  <p class="lead">{escape(c["intro"])}</p>
  <div class="btns"><a class="btn" href="{TG}">Написати в Telegram</a><a class="btn btn--line" href="tel:{PHONE}">{PHONE_TXT}</a></div>

  <h2>Ціни</h2>
  <p class="price__note">{escape(data["note"])}</p>
  <div class="price page__table">
    <table>
      <thead><tr><th>Робота</th><th>Ціна</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table>
  </div>

  <h2>Часті питання</h2>
  <div class="faq">
{faq}
  </div>

  <h2>Інші послуги</h2>
  <nav class="others" aria-label="Інші послуги">
{others}
  </nav>
</main>
<footer class="foot">
  <div class="wrap foot__in">
    <div><div class="foot__logo">HomeFix</div><p>Ремонтно-будівельні роботи<br>Кривий Ріг та найближчі села</p></div>
    <div class="foot__contacts">
      <a class="foot__phone" href="tel:{PHONE}">{PHONE_TXT}</a>
      <div>Влад · Telegram: <a href="{TG}">@GringoCook0LD</a></div>
      <div>Виїзди: пн–пт з 17:00, сб–нд 8:00–20:00</div>
    </div>
  </div>
</footer>
</body>
</html>
'''


for c in cats:
    out = ROOT / c["slug"] / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(service_page(c), encoding="utf-8")

urls = [SITE] + [SITE + c["slug"] + "/" for c in cats]
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
    + "</urlset>\n", encoding="utf-8")

llms = [f"# HomeFix — ремонтно-будівельні роботи в Кривому Розі", "",
        "> HomeFix — команда майстрів у Кривому Розі (Україна). Ремонт квартир і будинків, електрика, зварювання, паркани, покрівля, моноліт, прибудови, септики, відеоспостереження, майстер на годину, вивіз сміття.",
        "", f"- Телефон: {PHONE_TXT} (Влад)", f"- Telegram: {TG}",
        "- Район роботи: усі райони Кривого Рогу та найближчі села й селища",
        "- Виїзди: пн–пт з 17:00, сб–нд 8:00–20:00; заявки щодня",
        "- Замір і кошторис: 500 грн, зараховуються в оплату при замовленні робіт",
        f"- {data['note']}", "", "## Послуги"]
llms += [f"- [{c['h1']}]({SITE}{c['slug']}/): {c['intro']} Ціни {c['from']}." for c in cats]
(ROOT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
print(f"OK: {len(cats)} сторінок послуг, sitemap.xml, llms.txt")
