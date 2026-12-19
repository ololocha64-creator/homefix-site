# HomeFix — сайт

Статичний сайт ремонтно-будівельної компанії HomeFix (Кривий Ріг).

## Перевірте

- ціни «від» у картках послуг — орієнтовні середні по Кривому Рогу

## Фото

- `img/hero.jpg` — фон першого екрана (≈1920×1080)
- блоки `.ph` у розділі «Наші роботи» замініть на `<img src="img/work1.jpg" alt="...">`

## Для пошуку та AI-асистентів

- JSON-LD `HomeAndConstructionBusiness` і `FAQPage` у `<head>`
- `robots.txt` відкриває сайт для GPTBot, ClaudeBot, Google-Extended та інших

## Деплой

Будь-який статичний хостинг: GitHub Pages (Settings → Pages → main / root), Netlify, Cloudflare Pages.
