# HomeFix — сайт

Статичний сайт ремонтно-будівельної компанії HomeFix (Кривий Ріг).

## Послуги та ціни

Усі послуги й ціни — у `prices.json`. Після змін запустіть:

```
python3 tools/build.py
```

Скрипт оновить меню, картки, вікна з цінами та JSON-LD в `index.html`, а також 12 сторінок послуг, `sitemap.xml` і `llms.txt`. Ціна `null` — «за кошторисом», `0` — «безкоштовно».

## Фото

Покладіть фото робіт у `img/works/` (jpg/png/webp) і запустіть `python3 tools/build.py` — розділ «Наші об'єкти» з'явиться на головній сам. Назва файлу стане підписом: `vorota-z-khvirtkoyu.jpg` → «vorota z khvirtkoyu», тож краще називати файли українською: `ворота-з-хвірткою.jpg`.


## Для пошуку та AI-асистентів

- JSON-LD `HomeAndConstructionBusiness` і `FAQPage` у `<head>`
- `robots.txt` відкриває сайт для GPTBot, ClaudeBot, Google-Extended та інших

## Деплой

Будь-який статичний хостинг: GitHub Pages (Settings → Pages → main / root), Netlify, Cloudflare Pages.
