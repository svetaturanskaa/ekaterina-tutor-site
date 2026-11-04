# Сайт репетитора — Катерина Пархоменко

Статичний сайт (HTML + CSS + JS), без збірки та залежностей.

## Структура

```
index.html        — розмітка, SEO-теги, JSON-LD
css/style.css     — усі стилі
js/main.js        — меню, слайдер, переклад (UA/RU/RO/EN), модальне вікно
img/              — зображення (hero, about, slide-1..3, background, cursor)
favicon.svg       — іконка сайту
robots.txt
.nojekyll         — вимикає Jekyll на GitHub Pages
```

## Публікація на GitHub Pages

1. Завантажте вміст папки в репозиторій (гілка `main`).
2. Settings → Pages → Source: *Deploy from a branch* → `main` / `(root)`.
3. Сайт буде на `https://<користувач>.github.io/<репозиторій>/`.

## Перед публікацією замініть

У `index.html` знайдіть `YOUR-SITE.netlify.app` (canonical, og:url, og:image, twitter:image, JSON-LD) і вставте реальну адресу сайту.
