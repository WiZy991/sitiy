# СЫТЫЙ — интернет-магазин

Публичный сайт на Next.js и сервер на Django REST Framework. Бизнес-правила, цены, скидки, бонусы и доставка считаются только на backend.

## Локальный запуск

### Backend

```powershell
cd d:\project\sitiy
python -m venv .venv
.\.venv\Scripts\pip install -r backend\requirements.txt
cd backend
..\.venv\Scripts\python manage.py migrate
..\.venv\Scripts\python manage.py seed_demo
..\.venv\Scripts\python manage.py runserver
```

API: http://127.0.0.1:8000/api/docs/  
Админка: http://127.0.0.1:8000/admin/

Демо-доступы:

- владелец: `admin` / `SitiyAdmin2026!`
- менеджер заказов: `manager` / `SitiyManager2026!`
- покупатель: `+79940000001` / `Customer2026!`
- промокод: `SYTYY10`

### Frontend

```powershell
cd d:\project\sitiy\frontend
npm install
npm run dev
```

Сайт: http://localhost:3000

По умолчанию backend использует SQLite. Для PostgreSQL задайте `DATABASE_URL` в `backend/.env`.

## Развёртывание на VPS

Первый запуск с HTTPS и обновления через `git pull` описаны в [инструкции деплоя](deploy/README.md).

## Что реализовано

- Каталог, категории, поиск, карточка товара, избранное
- Корзина с серверным пересчётом, промокод и бонусы
- Оформление заказа гостем или из кабинета
- Доставка, самовывоз, слоты и оплата при получении: наличные, карта или QR
- Django Admin на Jazzmin: заказы, каталог, витрина, доставка, клиенты, лояльность и настройки сайта
- OpenAPI, sitemap, robots, базовое SEO
- Тесты критических сценариев корзины и заказа

Тарифы доставки и правила лояльности взяты с текущего сайта как стартовые и меняются в админ-панели.
