# Развёртывание СЫТЫЙ на VPS

Для production используется отдельный `compose.prod.yml`: Next.js, Django с Gunicorn, PostgreSQL и Caddy. Порты базы и приложений не публикуются. Caddy получает HTTPS-сертификат и обслуживает сайт, API, админку и файлы.

## Первый запуск

1. На VPS нужны Git, Docker с Compose v2 и свободные порты TCP 80 и 443. В DNS добавьте A-запись `sitiy-worldcashbox.ru` → `155.212.211.245`. Если у домена есть AAAA-запись, она должна указывать на этот же VPS по IPv6; иначе удалите её.
2. Клонируйте репозиторий. Для приватного репозитория используйте `git@github.com:WiZy991/sitiy.git` и отдельный SSH deploy key с доступом только на чтение.

   ```sh
   git clone https://github.com/WiZy991/sitiy.git /opt/sitiy
   cd /opt/sitiy
   ```

3. Создайте `.env` на VPS, если файла ещё нет. Команда генерирует отдельные значения для каждого секрета. При необходимости добавьте настройки SMTP из `.env.production.example`.

   ```sh
   if [ ! -e .env ]; then
     (
       set -eu
       umask 077
       db_password=$(openssl rand -hex 32)
       django_secret=$(openssl rand -hex 32)
       webhook_secret=$(openssl rand -hex 32)
       printf 'SITE_DOMAIN=sitiy-worldcashbox.ru\nPOSTGRES_PASSWORD=%s\nDJANGO_SECRET_KEY=%s\nPAYMENT_WEBHOOK_SECRET=%s\n' \
         "$db_password" "$django_secret" "$webhook_secret" > .env
     )
   fi
   ```

4. Запустите сервисы и заведите боевого администратора. Миграции и `collectstatic` выполняются при старте Django. Демо-данные не загружаются.

   ```sh
   docker compose -f compose.prod.yml up -d --build --wait
   docker compose -f compose.prod.yml exec backend python manage.py createsuperuser
   curl -fsS https://sitiy-worldcashbox.ru/api/v1/catalog/categories/
   ```

   Админка: <https://sitiy-worldcashbox.ru/admin/>. Перед приёмом заказов заполните каталог, настройки доставки и контакты, настройте SMTP и проверьте тестовый заказ.

## Обновление через Git

После `git push` в ветку `main`, на VPS:

```sh
cd /opt/sitiy
git pull --ff-only && docker compose -f compose.prod.yml up -d --build --wait
```

`.env`, PostgreSQL и загруженные фотографии не входят в Git. База и медиа сохраняются в Docker-томах при пересборке; не используйте `down -v` для обычного обновления. Храните резервные копии базы и медиа отдельно от VPS.

Если сервис не запустился, проверьте `docker compose -f compose.prod.yml ps` и `docker compose -f compose.prod.yml logs --tail=100`.
