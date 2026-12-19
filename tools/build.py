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


menu = "\n".join(
    f'        <li><a href="#{c["id"]}" data-open="{c["id"]}">{escape(c["name"])}</a></li>'
    for c in cats
)

cards = "\n".join(
    f'''    <a class="card" href="#{c["id"]}" data-open="{c["id"]}"><span class="num">{i:02d}</span><h3>{escape(c["name"])}</h3><p>{escape(c["text"])}</p><b>{escape(c["from"])}</b><span class="more">Усі ціни →</span></a>'''
    for i, c in enumerate(cats, 1)
)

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
html = put(html, "menu", menu)
html = put(html, "cards", cards)
html = put(html, "dialogs", "\n".join(dialogs))
html = put(html, "business", business_ld)
p.write_text(html, encoding="utf-8")
print(f"OK: {len(cats)} категорій, {len(offers)} позицій")
